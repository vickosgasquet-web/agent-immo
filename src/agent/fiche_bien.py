"""Fiche Markdown d'un bien (fiches/<id>.md) à partir du résultat de analyse.analyser_annonce."""
from __future__ import annotations

from agent.config import RACINE, Hypotheses
from agent.rapport import bloc_financier, e, pct

QUESTIONS_BASE = [
    "Procès-verbaux des 3 dernières assemblées générales (travaux votés ou envisagés, impayés, procédures).",
    "Montant réel des charges de copropriété (appel de fonds annuel) et part récupérable.",
    "Montant de la dernière taxe foncière.",
    "Diagnostics complets (DPE avec date, électricité, gaz, amiante, plomb, ERP).",
    "Raison de la vente et date de mise en vente ; baisses de prix éventuelles.",
    "Historique locatif : loyer pratiqué, durée des locations, vacance.",
    "Fonds de travaux de la copropriété (loi ALUR) et montant rattaché au lot.",
]
CHECKLIST_BASE = [
    "Humidité : traces, odeur, moisissures (angles, salle d'eau, sous les fenêtres).",
    "Électricité : âge du tableau, présence d'un différentiel 30 mA, prises suffisantes.",
    "Menuiseries : simple ou double vitrage, état des joints et volets.",
    "Parties communes : propreté, boîtes aux lettres, état de la cage d'escalier et de la toiture visible.",
    "Bruit : rue, voisins, bars ; visiter aussi en soirée si possible.",
    "Environnement : commerces, transports, stationnement, sentiment de sécurité.",
    "Fissures sur les murs porteurs ou en façade (drapeau rouge gros œuvre).",
]


def _questions(r: dict) -> list[str]:
    f, q = r["annonce"]["faits"], list(QUESTIONS_BASE)
    if f.get("dpe") in (None, ""):
        q.insert(0, "**DPE manquant** : classe énergie et GES, date du diagnostic.")
    if f.get("charges_copro_annuelles") is None:
        q.insert(0, "**Charges de copro inconnues** : montant annuel exact.")
    if f.get("taxe_fonciere") is None:
        q.insert(0, "**Taxe foncière inconnue** : montant du dernier avis.")
    if f.get("occupe"):
        q.append("Bien occupé : copie du bail, loyer, date d'échéance, dépôt de garantie.")
    return q


def _checklist(r: dict) -> list[str]:
    f, c = r["annonce"]["faits"], list(CHECKLIST_BASE)
    if (f.get("dpe") or "").upper() in ("E", "F", "G"):
        c.insert(0, "DPE médiocre : isolation, mode de chauffage, VMC ; chiffrer le passage à D/E.")
    if f.get("etage") in (0, "0") or f.get("etage") is None:
        c.append("Rez-de-chaussée / étage inconnu : sécurité, humidité remontante, luminosité.")
    return c


def _offre(r: dict) -> list[str]:
    prix, pmax, ref = r["annonce"]["faits"]["prix"], r["prix_max_cf0"], r["reference_dvf"]
    surf = r["annonce"]["faits"]["surface"]
    L = [f"- Prix affiché : {e(prix)} ({e(prix / surf)}/m²).",
         f"- Référence DVF ({ref['base']}, {ref['n']} ventes) : médiane {e(ref['mediane'] or 0)}/m², "
         f"1er quartile {e(ref['q1'] or 0)}/m² → valeur médiane du bien ≈ {e((ref['mediane'] or 0) * surf)}."]
    if pmax is None:
        L.append("- **Aucun prix ne permet un cash-flow ≥ 0** avec ces loyers et charges : ne pas faire d'offre sur cette base.")
        return L
    L.append(f"- Prix maximal pour un cash-flow ≥ 0 : **{e(pmax)}** ({pct(pmax / prix - 1)} vs affiché).")
    if pmax >= prix:
        L.append(f"- Fourchette d'offre suggérée : {e(prix * 0.92)} – {e(prix * 0.97)} (marge de négociation habituelle, "
                 "le cash-flow est déjà positif au prix affiché).")
    elif pmax >= 0.85 * prix:
        L.append(f"- Fourchette d'offre suggérée : **{e(pmax * 0.97)} – {e(pmax)}**, argumentée par la référence DVF, "
                 "les travaux et la durée de mise en vente.")
    else:
        L.append(f"- Écart de {pct(1 - pmax / prix, )} : une offre à {e(pmax)} n'est crédible que si le vendeur est pressé "
                 "(succession, bien qui traîne, travaux lourds à négocier).")
    return L


def fiche(r: dict, h: Hypotheses, apport_total: float, reserve: float) -> str:
    a, f, n = r["annonce"], r["annonce"]["faits"], r["note"]
    m = r["analyse"].meilleur
    src = a.get("source") or {}
    L = [f"# {f.get('titre') or (str(f['pieces']) + ' pièces ' + str(f['surface']) + ' m²')} — {f['ville']}", "",
         f"> **{n.classement}** · Note **{n.total:.0f}/100** · Cash-flow après impôt **{m.cf_apres_impot_mensuel:.0f} €/mois** "
         f"({'LMNP réel' if m.nom == 'lmnp_reel' else m.nom}) · Analyse du {date_txt()}",
         f"> Annonce : {src.get('url') or 'lien inconnu'} · id `{a['id']}`", "",
         *([f"![Photo de l'annonce](../data/photos/{a['id']}.jpg)", ""] if (RACINE / "data" / "photos" / f"{a['id']}.jpg").exists() else []),
         "## Résumé", "",
         f"1. {f['pieces']} pièce(s), {f['surface']} m², {e(f['prix'])} ({e(f['prix'] / f['surface'])}/m²), "
         f"DPE {f.get('dpe') or 'inconnu'}, {f.get('quartier') or 'quartier inconnu'}.",
         f"2. Loyer retenu {e(r['loyer']['retenu'])}/mois → rendement brut {pct(r['analyse'].rendement_brut)}, "
         f"cash-flow {m.cf_apres_impot_mensuel:.0f} €/mois après impôt.",
         f"3. Verdict : **{n.classement}** — {n.raison}", ""]
    L += ["## Note détaillée", "", "| Critère | Points |", "|---|---:|"] + [
        f"| {k} | {v:.1f} |" for k, v in n.details.items()] + [f"| **Total** | **{n.total:.1f} / 100** |", ""]
    L += ["## Faits (annonce et sources)", ""]
    for k, v in f.items():
        if k not in ("description",):
            L.append(f"- {k} : {'**inconnu**' if v in (None, '') else v}")
    if f.get("description"):
        L += ["", "> " + str(f["description"]).replace("\n", "\n> ")]
    ref = r["reference_dvf"]
    L += ["", f"- Référence DVF : {ref['base']} — médiane {e(ref['mediane'] or 0)}/m² ({ref['n']} ventes) ; "
          f"écart (prix + travaux)/m² : {pct(r['ecart_dvf']) if r['ecart_dvf'] is not None else 'inconnu'}.", ""]
    lo, tr = r["loyer"], r["travaux"]
    L += ["## Hypothèses", "",
          f"- Loyer meublé HC : bas {e(lo['bas'])} / central {e(lo['central'])} / haut {e(lo['haut'])} → **retenu {e(lo['retenu'])}** "
          f"({lo.get('source', 'comparables de l annonce')}).",
          *[f"  - comparable : {c}" for c in lo.get("comparables", [])],
          f"- Travaux : bas {e(tr['bas'])} / **probable {e(tr['probable'])}** / haut {e(tr['haut'])} — confiance {tr['confiance']} "
          f"({'; '.join(tr.get('postes', []))}).",
          f"- Copro retenue : {e(r['copro_retenue'])}/an{' (**hypothèse 30 €/m²**)' if f.get('charges_copro_annuelles') is None else ''} ; "
          f"taxe foncière retenue : {e(r['tf_retenue'])}/an{' (**hypothèse 1,5 mois de loyer**)' if f.get('taxe_fonciere') is None else ''}.", ""]
    L += ["## Analyse financière", "", bloc_financier(r["analyse"], r["stress"], h, apport_total, reserve)]
    ev = a.get("evaluation") or {}
    L += ["## Points forts"] + [f"- {x}" for x in ev.get("points_forts") or ["(à compléter)"]] + [""]
    L += ["## Drapeaux rouges et alertes"] + [f"- 🚩 {x}" for x in n.drapeaux_rouges] + [f"- ⚠️ {x}" for x in n.alertes] + (
        ["- Aucun"] if not (n.drapeaux_rouges or n.alertes) else []) + [""]
    L += ["## Questions à poser à l'agence / au vendeur"] + [f"- {q}" for q in _questions(r)] + [""]
    L += ["## Checklist de visite"] + [f"- [ ] {c}" for c in _checklist(r)] + [""]
    L += ["## Prix d'offre"] + _offre(r) + [""]
    if ev.get("avocat_du_diable"):
        L += ["## Avocat du diable"] + [f"- {x}" for x in ev["avocat_du_diable"]] + [""]
    return "\n".join(L)


def date_txt() -> str:
    from datetime import date
    return date.today().isoformat()
