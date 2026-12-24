"""Analyse complète d'une annonce (YAML dans data/annonces/<id>.yaml) → résultat structuré.

Format d'annonce : voir data/annonces/MODELE.yaml. Toute donnée absente reste `null` (= inconnu) :
elle est remplacée par une valeur PRUDENTE, signalée, et génère une question au vendeur.
"""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path

import yaml

from agent import notation as nt
from agent.calculs.capacite import capacite_emprunt, taux_endettement, apres_achat
from agent.calculs.cashflow import Analyse, Bien, analyser, prix_max_cashflow_nul
from agent.calculs.stress import executer_stress
from agent.config import RACINE, Hypotheses
from agent.marche import dvf

class SansFicheMarche(ValueError):
    """Commune sans fiche marché et sans loyer d'hypothèse dans l'annonce : analyse impossible sans inventer."""


CLES_ESSENTIELLES = {"charges_copro_annuelles": "charges de copropriété", "dpe": "DPE",
                     "taxe_fonciere": "taxe foncière"}
TRAVAUX_DEFAUT = {"bas": 0, "probable": 3000, "haut": 8000, "confiance": "faible",
                  "postes": ["estimation par défaut : photos/descriptif non encore analysés"]}


def charger_marche(code_insee: str, racine: Path = RACINE) -> dict | None:
    for f in (racine / "data" / "marches").glob("*.yaml"):
        m = yaml.safe_load(f.read_text(encoding="utf-8"))
        if str(m.get("code_insee")) == str(code_insee):
            return m
    return None


def typologie(pieces: int) -> str:
    return dvf.typologie(pieces)


def reference_dvf(f: dict, racine: Path = RACINE) -> dict:
    """Médiane DVF de comparaison : rayon 500 m puis 1 km (même typologie, depuis 2023), sinon commune."""
    chemin = racine / "data" / "dvf" / f"{f['code_insee']}.csv"
    if not chemin.exists():
        return {"mediane": None, "q1": None, "n": 0, "base": "aucune donnée DVF pour la commune"}
    ventes = dvf.lire(chemin)
    t = typologie(f["pieces"])
    if f.get("lat") is not None and f.get("lon") is not None:
        for rayon in (500, 1000):
            z = dvf.autour(ventes, f["lat"], f["lon"], rayon, t, depuis="2023-01-01")
            if len(z) >= 8:
                s = dvf.stats(z)
                return {"mediane": s.mediane_m2, "q1": s.q1_m2, "n": s.n, "base": f"{t} à moins de {rayon} m, ventes 2023+"}
    der = max(v.annee for v in ventes)
    z = [v for v in ventes if v.typologie == t and v.annee >= der - 1]
    s = dvf.stats(z)
    return {"mediane": s.mediane_m2, "q1": s.q1_m2, "n": s.n, "base": f"{t} commune, ventes {der - 1}–{der} (adresse inconnue)"}


# Le loyer au m² baisse avec la surface : au-delà de la surface courante d'une typologie, les m² comptent pour moitié.
SEUIL_NEGOCIATION = 0.85  # prix max CF ≥ 0 ≥ 85 % du prix affiché → « À négocier »
SURFACE_MAX_LOYER = {"T1": 30, "T2": 50, "T3": 70, "T4+": 90}
COEF_T4_PLUS = 0.9  # T4+ : grille T3 × 0,9 (peu de demande meublée sur les grands logements)
# Surface plausible par nombre de pièces (règle anti-erreur n°4) : hors bornes → drapeau rouge.
SURFACE_PLAUSIBLE = {1: (9, 40), 2: (25, 65), 3: (40, 90), 4: (55, 120)}


_MONTANT = re.compile(r"(?<![\d,.])(\d{1,3}(?:[\s\u202f.]\d{3})+|\d+)(?:,(\d{1,2}))?\s*(?:€|euros?)")


_PAR_AN = re.compile(r"\s*(?:HC|HT|TTC|CC)?\s*(?:/\s*an\b|par an\b|annuel)", re.I)


def _montant_euros(texte: str, mensuel: bool = False) -> float | None:
    """Premier montant en euros d'un texte français : « 401,83 € » → 401.83, « 6 208,53 € » → 6208.53.

    mensuel=True : un montant annoncé « /an », « par an » ou « annuel » est ramené au mois (÷ 12)."""
    m = _MONTANT.search(texte)
    if not m:
        return None
    entier = re.sub(r"\D", "", m.group(1))
    montant = float(f"{entier}.{m.group(2)}" if m.group(2) else entier)
    if mensuel and _PAR_AN.match(texte, m.end()):
        montant /= 12
    return montant


def bail_en_cours(f: dict) -> dict | None:
    """Bien vendu loué : loyer HC du bail en cours (faits.loyer_actuel_hc ou texte de faits.bail_connu).

    Meublé seulement si l'annonce le dit ; sinon location NUE (prudent : pas de LMNP tant que le bail court)."""
    if not f.get("occupe"):
        return None
    texte = str(f.get("bail_connu") or "")
    loyer = f.get("loyer_actuel_hc")
    if loyer is None:
        loyer = _montant_euros(texte, mensuel=True)
    if loyer is None:
        return None
    meuble = f.get("bail_meuble")
    if meuble is None:
        meuble = bool(re.search(r"meubl", texte, re.I))
    cc = f.get("loyer_actuel_hc") is None and bool(re.search(r"charges? compris|\bCC\b", texte, re.I))
    if cc:  # loyer charges comprises : on retire la part récupérable estimée des charges de copro
        copro = f.get("charges_copro_annuelles")
        copro = copro if copro is not None else 30 * f["surface"]
        loyer = float(loyer) - copro * 0.4 / 12
    return {"loyer": float(loyer), "meuble": bool(meuble), "charges_comprises": cc}


def qpv_probable(f: dict, marche: dict | None) -> str | None:
    """Nom du QPV de la fiche marché dont un mot distinctif apparaît dans le quartier/adresse de l'annonce."""
    if not marche:
        return None
    lieu = " ".join(str(f.get(k) or "") for k in ("quartier", "adresse_approx")).lower()
    if not lieu.strip():
        return None
    generiques = {"centre", "ville", "et", "de", "du", "la", "le", "les", "des", "périphérie", "peripherie", "d'argent"}
    for entree in marche.get("qpv", {}).get("liste", []) if isinstance(marche.get("qpv"), dict) else marche.get("qpv", []):
        nom = re.sub(r"\*|\(.*?\)|⚠️.*", "", str(entree)).strip()
        for morceau in re.split(r"\s·\s", nom):
            mots = [m for m in re.split(r"[\s\-–']+", morceau.lower()) if len(m) > 3 and m not in generiques]
            if mots and any(re.search(r"\b" + re.escape(m) + r"\b", lieu) for m in mots):
                return morceau.strip()
    return None


def loyer_hypothese(a: dict, marche: dict | None, h: Hypotheses) -> dict:
    f, hyp = a["faits"], (a.get("hypotheses") or {})
    bail = bail_en_cours(f)
    if bail:
        c = bail["loyer"]
        l = {"bas": c, "central": c, "haut": c, "retenu": c, "bail": True,
             "source": f"loyer du bail en cours indiqué dans l'annonce ({'meublé' if bail['meuble'] else 'location nue'}"
                       + (", annoncé charges comprises : part récupérable estimée déduite" if bail["charges_comprises"] else "") + ")"}
        return l
    if hyp.get("loyer"):
        l = dict(hyp["loyer"])
    elif marche:
        t = typologie(f["pieces"])
        grille = marche["loyers"]["hypothese_meuble_hc_eur_m2"]
        g, coef = (grille[t], 1.0) if t in grille else (grille["T3"], COEF_T4_PLUS)
        smax = SURFACE_MAX_LOYER[t]
        s_eff = min(f["surface"], smax) + 0.5 * max(f["surface"] - smax, 0)
        l = {k: round(g[k] * coef * s_eff) for k in ("bas", "central", "haut")}
        l["source"] = (f"hypothèse fiche marché {marche['ville']} ({t}{' = T3 × 0,9' if coef < 1 else ''}, €/m² × "
                       f"{s_eff:g} m² pondérés{' — m² au-delà de ' + str(smax) + ' m² comptés pour moitié' if f['surface'] > smax else ''}), confiance faible")
    else:
        raise SansFicheMarche(f"Pas de fiche marché pour {f['ville']} ({f['code_insee']}) ni de loyer d'hypothèse.")
    l["retenu"] = l["bas"] + (l["central"] - l["bas"]) * 0.5
    plafond = hyp.get("loyer_reference_majore_mensuel")
    if plafond is not None and l["retenu"] > plafond:
        l["retenu"], l["plafonne"] = plafond, True
    return l


def analyser_annonce(a: dict, h: Hypotheses, racine: Path = RACINE) -> dict:
    f = a["faits"]
    ev = a.get("evaluation") or {}
    hyp = a.get("hypotheses") or {}
    marche = charger_marche(f["code_insee"], racine)
    t = typologie(f["pieces"])
    manquantes = [lib for cle, lib in CLES_ESSENTIELLES.items() if f.get(cle) in (None, "")]
    alertes: list[str] = []

    loyer = loyer_hypothese(a, marche, h)
    penalites = list(ev.get("penalites") or [])
    qpv = qpv_probable(f, marche)
    if qpv and "qpv" not in penalites:
        penalites.append("qpv")
        alertes.append(f"Quartier probablement en QPV « {qpv} » (d'après le nom du quartier) : vérifier l'adresse exacte sur sig.ville.gouv.fr.")
    texte_bien = " ".join(str(f.get(k) or "") for k in ("etat", "travaux_mentionnes", "description", "titre")).lower()
    a_renover = bool(re.search(r"à rénover|a renover|rénovation (complète|totale|à prévoir)|projet de rénovation|plateau|gros travaux|travaux à prévoir|à rafraîchir|rafraîchissement à prévoir", texte_bien))
    if hyp.get("travaux"):
        travaux = hyp["travaux"]
    elif a_renover:  # règle anti-erreur n°3 : travaux en fourchette probable-haute tant que non chiffrés
        lourd = bool(re.search(r"à rénover|a renover|plateau|rénovation (complète|totale)|projet de rénovation|gros travaux", texte_bien))
        tm2 = (200, 400, 700) if lourd else (80, 150, 300)
        travaux = {"bas": tm2[0] * f["surface"], "probable": tm2[1] * f["surface"], "haut": tm2[2] * f["surface"],
                   "confiance": "faible", "postes": [f"estimation par défaut {tm2[1]} €/m² : annonce « {'à rénover' if lourd else 'à rafraîchir'} »"]}
    else:
        travaux = TRAVAUX_DEFAUT
    copro = f.get("charges_copro_annuelles")
    copro_ret = copro if copro is not None else 30 * f["surface"]
    tf = f.get("taxe_fonciere")
    tf_ret = tf if tf is not None else 1.5 * loyer["retenu"]
    mobilier = h.mobilier_par_typo.get("studio" if f["pieces"] <= 1 else t, 6000)
    bail = bail_en_cours(f)
    if bail:
        alertes.append(f"Vendu loué : loyer réel {bail['loyer']:.0f} € HC "
                       f"({'meublé' if bail['meuble'] else 'location nue, donc pas de LMNP tant que le bail court'}) ; "
                       "demander bail, date d'échéance, dépôt de garantie, historique de paiement.")
    if bail and marche:  # règle anti-erreur n°4 : loyer du bail très au-dessus du marché → à vérifier
        ref_l = loyer_hypothese({"faits": dict(f, occupe=False), "hypotheses": {}}, marche, h)
        if bail["loyer"] > 1.3 * ref_l["haut"]:
            alertes.append(f"Loyer du bail ({bail['loyer']:.0f} €) > 130 % du haut de fourchette du marché "
                           f"({ref_l['haut']:.0f} €) : vérifier bail, durée, saisonnier/colocation, pérennité à la relocation.")
            badges_pre = ["loyer à vérifier"]
        else:
            badges_pre = []
    else:
        badges_pre = []
    meuble = bail["meuble"] if bail else True
    if not meuble:
        mobilier = 0
    bien = Bien(prix=f["prix"], surface=f["surface"], loyer_mensuel=loyer["retenu"], meuble=meuble,
                charges_copro_annuelles=copro_ret, taxe_fonciere_annuelle=tf_ret,
                frais_agence=0 if f.get("frais_agence_inclus", True) else (f.get("frais_agence") or 0),
                travaux=travaux["probable"], travaux_haut=travaux["haut"], mobilier=mobilier,
                vacance_mois=hyp.get("vacance_mois") or (1.5 if f["pieces"] <= 1 else 1))
    an: Analyse = analyser(bien, h)
    stress = executer_stress(bien, h)
    pmax = prix_max_cashflow_nul(bien, h)
    cf = an.meilleur.cf_apres_impot_mensuel
    cap = capacite_emprunt(h, loyer["retenu"])

    ref = reference_dvf(f, racine)
    ecart = None
    if ref["mediane"]:
        ecart = (f["prix"] + travaux["probable"]) / f["surface"] / ref["mediane"] - 1

    nv = (marche or {}).get("notation_ville", {})
    if not marche:
        alertes.append("Commune sans fiche marché : scores ville à 0 (prudent).")
    demande = nv.get("demande_ville_sur_6", 0) + (ev.get("demande_quartier_sur_5") if ev.get("demande_quartier_sur_5") is not None else 1) + (ev.get("typologie_sur_4") if ev.get("typologie_sur_4") is not None else 2)
    if ev.get("demande_quartier_sur_5") is None:
        alertes.append("Demande quartier non évaluée : 1/5 par défaut.")
    charges_m2 = copro / f["surface"] if copro is not None else None
    details = {
        "Cash-flow": nt.score_cashflow(cf),
        "Stress": nt.score_stress([s.cf_apres_impot_mensuel for s in stress]),
        "Prix vs DVF": nt.score_prix_dvf(ecart),
        "Demande locative": float(demande),
        "DPE et travaux": float(nt.score_dpe_travaux(f.get("dpe"), travaux["probable"], f["prix"], travaux["confiance"])),
        "Dynamique ville": float(nv.get("dynamique_sur_10", 0)),
        "Copropriété": float(nt.score_copro(charges_m2, ev.get("travaux_votes"), ev.get("sante_copro_sur_1"),
                                            bool(ev.get("pv_ag_lus")))),
        "Liquidité": float(nt.score_liquidite(f["pieces"], f.get("etage"), f.get("ascenseur"), (ev.get("emplacement_sur_2") if ev.get("emplacement_sur_2") is not None else 1))),
        "Pénalités": nt.penalite(penalites),
    }
    total = round(sum(details.values()), 1)

    drapeaux = list(ev.get("drapeaux_rouges") or [])
    dpe = (f.get("dpe") or "").upper()
    if dpe in ("F", "G"):
        drapeaux.append(f"DPE {dpe} : location interdite {'depuis 2025' if dpe == 'G' else 'en 2028'}")
    smin, smax = SURFACE_PLAUSIBLE.get(min(f["pieces"], 4), (0, 1e9))
    if not smin <= f["surface"] <= smax:
        drapeaux.append(f"surface {f['surface']} m² incohérente avec {f['pieces']} pièce(s) : vérifier la surface Carrez")
    if ref["mediane"] and f["prix"] / f["surface"] < 0.5 * ref["mediane"]:
        drapeaux.append("prix/m² < 50 % de la médiane DVF : vérifier (arnaque, état, occupation, viager ?)")
    if loyer.get("plafonne"):
        alertes.append("Loyer plafonné par l'encadrement (loyer de référence majoré).")
    if copro is not None and charges_m2 is not None and charges_m2 < 8:
        alertes.append(f"Charges de copro anormalement basses ({charges_m2:.0f} €/m²/an) : vérifier.")

    elim = None
    a_negocier = False
    patrimonial = bool((marche or {}).get("patrimonial"))
    if ev.get("eliminatoire"):
        elim = ev["eliminatoire"]
    elif f.get("type_vente") in ("viager", "nue-propriété", "nue-propriete"):
        elim = f"Vente en {f['type_vente']} : hors stratégie."
    elif re.search(r"sous offre|sous compromis", str(f.get("description") or ""), re.I):
        elim = "Annonce « sous offre / sous compromis » : plus disponible."
    elif re.search(r"bail commercial", str(f.get("description") or ""), re.I) and re.search(r"résidence|ehpad|services|étudiante|seniors", str(f.get("description") or ""), re.I):
        elim = "Résidence de services en bail commercial : hors stratégie."
    elif f.get("occupe") and not bail_en_cours(f):
        elim = "Bien occupé sans information sur le bail."
    elif dpe == "G":
        travaux_e = hyp.get("travaux_pour_dpe_E_haut")
        marge = (ref["mediane"] * f["surface"] - f["prix"]) if ref["mediane"] else None
        if travaux_e is None or marge is None or marge < travaux_e:
            elim = "DPE G : décote vs DVF insuffisante (ou travaux pour atteindre E non chiffrés)."
    if elim is None and an.financement.emprunt > cap:
        elim = f"Hors budget : emprunt {an.financement.emprunt:,.0f} € > capacité {cap:,.0f} €.".replace(",", " ")
    if elim is None and cf < -50:
        if patrimonial:
            alertes.append(f"Cash-flow {cf:.0f} €/mois < −50 : NON éliminé car zone patrimoniale (à arbitrer).")
        else:
            elim = f"Cash-flow {cf:.0f} €/mois après impôt (< −50 €/mois)."
    # « À négocier » (validé le 2026-12-01) : cash-flow négatif, mais le prix max pour un cash-flow ≥ 0
    # est à ≤ 15 % du prix affiché → à surveiller avec une offre chiffrée (le filtre cash-flow est levé).
    if cf < 0 and pmax is not None and pmax >= SEUIL_NEGOCIATION * f["prix"] and (elim is None or elim.startswith("Cash-flow")):
        elim, a_negocier = None, True

    # Badges (n'excluent rien, servent au tri du tableau de bord)
    badges: list[str] = list(badges_pre)
    prix_bas = ecart is not None and ecart <= -0.15
    peu_travaux = (dpe not in ("F", "G") and not f.get("travaux_mentionnes")
                   and not any(m in str(f.get("etat") or "").lower() for m in ("rénov", "renov", "travaux", "rafraîch")))
    centre = (((marche or {}).get("dvf") or {}).get("par_distance_au_centre_2024_2025") or {}).get("centre")
    dist = (dvf.distance_m(centre[0], centre[1], f["lat"], f["lon"])
            if centre and f.get("lat") is not None and f.get("lon") is not None else None)
    _q = (marche or {}).get("qpv") or []
    qpv_centre = [q for q in (_q.get("liste", []) if isinstance(_q, dict) else _q) if "centre" in str(q).lower()]
    if qpv_centre and "qpv" not in penalites and dist is not None and dist <= 800:
        alertes.append("Centre-ville classé QPV « Centre Ville » sur une grande partie : vérifier si l'adresse est dans le périmètre (sig.ville.gouv.fr).")
    bien_place = dist is not None and dist <= 1500 and not set(penalites) & {"qpv", "nuisance"}
    if prix_bas and peu_travaux and bien_place:
        badges.append("opportunité")
        alertes.append(f"Opportunité : {-ecart:.0%} sous la médiane DVF, {dist / 1000:.1f} km du centre, peu de travaux "
                       "annoncés (QPV et état à vérifier).")
    elif prix_bas:
        badges.append("prix bas")
    if a_negocier:
        badges.append("à négocier")

    hist = f.get("historique_prix") or []
    baisse = len(hist) >= 2 and hist[-1]["prix"] < hist[0]["prix"]
    pub = f.get("date_publication")
    if pub and (date.today() - date.fromisoformat(str(pub))).days > 90:
        baisse = True
        alertes.append("En ligne depuis plus de 90 jours : levier de négociation.")

    note = nt.classer(nt.Note(details=details, total=total, eliminatoire=elim, infos_manquantes=manquantes,
                              drapeaux_rouges=drapeaux, alertes=alertes), baisse_prix_probable=baisse,
                     offre_max=pmax if a_negocier else None, prix=f["prix"])
    if baisse:
        badges.append("baisse de prix")
    if manquantes:
        badges.append("info manquante")
    if drapeaux:
        badges.append("drapeau rouge")
    h2 = apres_achat(h, an.financement.mensualite_totale, loyer["retenu"])
    return {"id": a["id"], "annonce": a, "marche": marche, "bien": bien, "analyse": an, "stress": stress,
            "prix_max_cf0": pmax, "loyer": loyer, "travaux": travaux, "copro_retenue": copro_ret, "tf_retenue": tf_ret,
            "reference_dvf": ref, "ecart_dvf": ecart, "note": note, "capacite": cap,
            "endettement_apres": taux_endettement(h2), "capacite_restante": capacite_emprunt(h2),
            "baisse_prix_probable": baisse, "badges": badges, "a_negocier": a_negocier, "distance_centre_m": dist}


def charger_annonce(chemin: Path) -> dict:
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))
