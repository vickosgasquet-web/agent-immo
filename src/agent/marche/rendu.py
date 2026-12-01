"""Rendu Markdown d'une fiche marché à partir de son YAML (data/marches/<ville>.yaml).

Les chiffres viennent du YAML (collecte + scripts) ; les textes d'analyse (en_bref, lecture, avocat…)
sont des champs du YAML rédigés par l'agent et relus.
"""
from __future__ import annotations

from agent.config import Hypotheses
from agent.marche.biens_types import evaluer


def _e(x) -> str:
    return "—" if x is None else f"{x:,.0f}".replace(",", " ")


def _p(x, signe: bool = True) -> str:
    return "—" if x is None else (f"{x * 100:+.1f} %" if signe else f"{x * 100:.1f} %").replace(".", ",")


def _f(x) -> str:
    return "—" if x is None else f"{x:g}".replace(".", ",")


def _liste(items) -> list[str]:
    return [f"- {i}" for i in items]


def section_dvf(d: dict) -> list[str]:
    L = [f"Source : {d['source']} (généré le {d['genere_le']}). Filtre : {d['filtre']}.", "",
         "| Année | Ventes | Médiane €/m² | Q1 – Q3 €/m² | Prix médian |", "|---|---:|---:|---|---:|"]
    for a, s in d["par_annee"].items():
        L.append(f"| {a} | {s['n']} | {_e(s['mediane_eur_m2'])} | {_e(s['q1_eur_m2'])} – {_e(s['q3_eur_m2'])} | {_e(s['mediane_prix'])} € |")
    ev = d["evolution_mediane"]
    L += ["", "Évolution de la médiane : " + " · ".join(f"**{_p(v)}** sur {k.replace('_', ' ')}" for k, v in ev.items()), ""]
    cle = next(k for k in d if k.startswith("par_typologie_") and k.endswith(d["periode"][-4:]))
    L += [f"**Par typologie ({cle[-9:].replace('_', '–')})**", "",
          "| Typo | Ventes | Médiane €/m² | Q1 – Q3 | Prix médian | Surface médiane |", "|---|---:|---:|---|---:|---:|"]
    for t, s in d[cle].items():
        L.append(f"| {t} | {s['n']} | {_e(s['mediane_eur_m2'])} | {_e(s['q1_eur_m2'])} – {_e(s['q3_eur_m2'])} | "
                 f"{_e(s['mediane_prix'])} € | {_f(s['mediane_surface'])} m² |")
    zk = next((k for k in d if k.startswith("par_distance_au_centre")), None)
    if zk:
        z = d[zk]
        L += ["", f"**Par distance au centre ({z.get('centre_libelle', 'centre')}), 2024–2025** — médiane €/m² (nb de ventes)", "",
              "| Zone | Tous | T1 | T2 | T3 |", "|---|---|---|---|---|"]
        for nom, x in z["zones"].items():
            L.append(f"| {nom} | " + " | ".join(f"{_e(x[t]['mediane_eur_m2'])} ({x[t]['n']})" for t in ["tous", "T1", "T2", "T3"]) + " |")
    L.append("")
    return L


def section_insee(i: dict) -> list[str]:
    pop = i.get("population", {})
    ans = sorted(pop)[-3:]
    vac, cho = i.get("logements_vacants_pct", {}), i.get("chomage_15_64_pct", {})
    return [f"Source : {i['source']}, consulté le {i['date_consultation']}.", "",
            "| Indicateur | Valeur |", "|---|---|",
            "| Population | " + " → ".join(f"{_e(pop[a])} ({a})" for a in ans) + " |",
            "| Logements vacants | " + " → ".join(f"{_f(v)} % ({a})" for a, v in vac.items()) + " |",
            f"| Résidences principales louées | {_f(i.get('locataires_pct_rp'))} % (dont HLM {_f(i.get('hlm_pct_rp'))} %) ; "
            f"ancienneté moyenne des locataires {_f(i.get('anciennete_emmenagement_locataires_ans'))} ans |",
            f"| Petits logements (rés. principales) | 1 pièce {_f(i.get('rp_1_piece_pct'))} % · 2 pièces {_f(i.get('rp_2_pieces_pct'))} % |",
            "| Chômage 15–64 ans (recensement) | " + " → ".join(f"{_f(v)} % ({a})" for a, v in cho.items()) + " |",
            f"| Niveau de vie médian / taux de pauvreté | {_e(i.get('niveau_vie_median_eur'))} € / {_f(i.get('taux_pauvrete_pct'))} % |",
            f"| Étudiants (part des 15–64 ans) / scolarisés 18–24 ans | {_f(i.get('etudiants_15_64_pct'))} % / {_e(i.get('scolarises_18_24'))} |",
            ""]


def section_risques(g: dict) -> list[str]:
    principaux = [r for r in g["risques_commune"] if not r.startswith(("Effet ", "Par ", "Affaissements", "Eboulement",
                                                                      "Glissement", "Tassements"))]
    c = g["catnat"]
    L = [f"Source : {g['source']}, consultée le {g['date_consultation']}.", "",
         f"- Risques recensés : {', '.join(principaux)}.",
         f"- Plans de prévention : " + (", ".join(f"{p['nom']} ({p['type']}, modifié le {p['modification']})" for p in g["pprn"]) or "aucun recensé") + ".",
         f"- Sismicité : {g['sismicite']} · radon : classe {g['radon_classe']}"
         + (f" · argiles au centre : {g['argiles_au_centre'].lower()}" if g.get("argiles_au_centre") else "") + ".",
         f"- **{c['total']} arrêtés CatNat** : " + ", ".join(f"{v} {k.lower()}" for k, v in c["par_type"].items())
         + f". Derniers : {', '.join(c['derniers'][-2:])}.",
         *([f"- ⚠️ L'inondation n'apparaît pas dans la liste GASPAR, alors que la commune compte "
             f"{sum(v for k, v in c['par_type'].items() if 'Inondation' in k)} arrêtés CatNat inondation"
             + (" et un plan de prévention inondation" if any("I" in p["type"].split("-")[-1] for p in g["pprn"]) else "")
             + " : risque **bien réel**."]
           if "Inondation" not in g["risques_commune"] and any("Inondation" in k for k in c["par_type"]) else []),
         "- ➜ Zonage PPRI à vérifier **à l'adresse** de chaque annonce (zone rouge = éliminatoire, bleue = −5).", ""]
    return L


def section_biens_types(m: dict, h: Hypotheses) -> list[str]:
    res = evaluer(m, h)
    L = ["| Bien type | Prix | Loyer | Rdt brut | **Cash-flow après impôt** | Prix max CF ≥ 0 | Décote nécessaire | Capacité |",
         "|---|---:|---:|---:|---:|---:|---:|:---:|"]
    for r in res:
        L.append(f"| {r['nom']}, {_f(r['surface'])} m² | {_e(r['prix'])} € | {r['loyer']} € | {_p(r['rendement_brut'], False)} | "
                 f"**{r['cf']:.0f} €** | {_e(r['prix_max_cf0'])} € | {_p(r['decote_necessaire'])} | "
                 f"{'✅' if r['dans_capacite'] else '❌ hors budget'} |")
    return L + [""]


def section_loyers_hyp(m: dict) -> list[str]:
    hy = m["loyers"]["hypothese_meuble_hc_eur_m2"]
    L = ["**Loyers meublés HC retenus (€/m²/mois) — HYPOTHÈSE, confiance faible**", "",
         "| Typo | Bas | Central | Haut | Retenu |", "|---|---:|---:|---:|---:|"]
    for t in ["T1", "T2", "T3"]:
        if t in hy:
            x = hy[t]
            L.append(f"| {t} | {_f(x['bas'])} | {_f(x['central'])} | {_f(x['haut'])} | {_f((x['bas'] + x['central']) / 2)} |")
    L += ["", f"Méthode : {m['loyers'].get('methode', '')}", ""]
    return L


def fiche(m: dict, h: Hypotheses) -> str:
    L = [f"# Fiche marché — {m['ville']} ({m['code_insee']})", "",
         f"> Rôle : **{m['role']}** · Fiche du **{m['date_fiche']}** · À rafraîchir après le **{m['a_rafraichir_apres']}**",
         f"> Données : `data/marches/{m['fichier']}.yaml` · Ventes DVF filtrées : `data/dvf/{m['code_insee']}.csv`", "",
         "## En bref", ""] + [f"{n}. {t}" for n, t in enumerate(m["en_bref"], 1)] + ["", "---", "", "## 1. FAITS (sourcés)", "",
         "### 1.1 Prix de vente réels — DVF (appartements anciens)", ""] + section_dvf(m["dvf"])
    if m.get("faits_prix_secondaires"):
        L += ["**Sources secondaires (annonces/estimations, non retenues pour la notation)**"] + _liste(m["faits_prix_secondaires"]) + [""]
    L += ["### 1.2 Loyers et encadrement", ""] + _liste(m["faits_loyers"]) + ["",
          "### 1.3 Démographie, logement, emploi — INSEE", ""] + section_insee(m["insee"])
    if m.get("faits_dynamique"):
        L += ["### 1.4 Dynamique, projets, enseignement supérieur", ""] + _liste(m["faits_dynamique"]) + [""]
    L += ["### 1.5 Fiscalité locale", ""] + _liste(m["faits_fiscalite"]) + ["",
          "### 1.6 Risques — Géorisques", ""] + section_risques(m["risques"]) + [
          "### 1.7 Quartiers prioritaires (QPV) — INSEE Flash Occitanie, déc. 2024 (contours au 01/01/2024)", ""] + _liste(m["qpv"]) + [
          "", "---", "", "## 2. HYPOTHÈSES", ""] + section_loyers_hyp(m) + [
          "Autres : copro inconnue 30 €/m²/an, taxe foncière 1,5 mois de loyer, sans travaux, mobilier par défaut, "
          "vacance 1 mois (1,5 pour T1).", "", "---", "",
          "## 3. LECTURE — autofinancement possible ?", "",
          "Calculs : `src/agent/marche/biens_types.py` (scripts testés). Profil : 3,90 % / 25 ans, apport ≤ 20 k€, TMI 11 %.", ""]
    L += section_biens_types(m, h)
    L += ["### Ce que ça signifie"] + _liste(m["lecture"]) + ["", "### Avocat du diable"] + _liste(m["avocat"]) + [
          "", "---", "", "## 4. Préparation de la notation (scores ville, à valider au calibrage)"] + _liste(m["scores"]) + [
          "", "## 5. Lacunes à combler"] + [f"- [ ] {x}" for x in m["lacunes"]] + ["", "## Sources"] + [
          f"- [{t}]({u})" for t, u in m["sources"]] + [""]
    return "\n".join(L)


def synthese_zones(marches: list[dict], h: Hypotheses) -> str:
    """Tableau comparatif de toutes les fiches marché (une ligne par commune)."""
    L = ["# Synthèse des zones — autofinancement possible ?", "",
         "> Généré par `python -m agent fiches-marche` à partir de `data/marches/*.yaml`. Profil : 3,90 % / 25 ans, "
         "apport ≤ 20 k€, TMI 11 %. Loyers = hypothèses à confiance faible (voir chaque fiche).", "",
         "| Commune | Rôle | Médiane DVF 2025 €/m² | Évol. 1 an | Évol. 4 ans | Vacance | Locataires | "
         "Meilleur bien type (CF après impôt) | Décote mini nécessaire |",
         "|---|---|---:|---:|---:|---:|---:|---|---:|"]
    lignes = []
    for m in marches:
        d, i = m["dvf"], m.get("insee", {})
        der = d["periode"][-4:]
        res = evaluer(m, h)
        best = max(res, key=lambda r: r["cf"])
        decotes = [r["decote_necessaire"] for r in res if r["decote_necessaire"] is not None]
        vac = i.get("logements_vacants_pct", {})
        lignes.append((max(decotes) if decotes else -9, f"| [{m['ville']}]({m['fichier']}.md) | {m['role']} | "
                       f"{_e(d['par_annee'][der]['mediane_eur_m2'])} | "
                       f"{_p(d['evolution_mediane'].get('1_an'))} | {_p(d['evolution_mediane'].get('4_ans'))} | "
                       f"{_f(vac[sorted(vac)[-1]]) if vac else '—'} % | {_f(i.get('locataires_pct_rp'))} % | "
                       f"{best['nom']} : **{best['cf']:.0f} €/mois** | {_p(max(decotes)) if decotes else '—'} |"))
    L += [l for _, l in sorted(lignes, key=lambda x: -x[0])]
    return "\n".join(L) + "\n"
