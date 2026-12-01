"""Passage complet : annonces (data/annonces/*.yaml) → analyse → notation → fiches → historique → résumé."""
from __future__ import annotations

from datetime import date
from pathlib import Path

import yaml

from agent import historique
from agent.analyse import SansFicheMarche, analyser_annonce, charger_annonce
from agent.config import RACINE, charger
from agent.fiche_bien import fiche


def passage(racine: Path = RACINE) -> str:
    h = charger(racine)
    profil = yaml.safe_load((racine / "config" / "profil.yaml").read_text(encoding="utf-8"))
    apport, reserve = profil["apport"]["total"], profil["apport"]["reserve_securite"]
    hist_path = racine / "data" / "annonces.json"
    hist = historique.charger(hist_path)
    resultats, ecartees = [], []
    for f in sorted((racine / "data" / "annonces").glob("*.yaml")):
        if f.stem == "MODELE":
            continue
        a = charger_annonce(f)
        try:
            r = analyser_annonce(a, h, racine)
        except SansFicheMarche:
            ecartees.append((a["id"], a["faits"]["ville"]))
            continue
        (racine / "fiches").mkdir(exist_ok=True)
        (racine / "fiches" / f"{a['id']}.md").write_text(fiche(r, h, apport, reserve), encoding="utf-8")
        n, m = r["note"], r["analyse"].meilleur
        e = historique.enregistrer(hist, a["id"], a["faits"], (a.get("source") or {}).get("url"), {
            "date": date.today().isoformat(), "note": n.total, "classement": n.classement, "raison": n.raison,
            "cashflow": round(m.cf_apres_impot_mensuel, 2), "rendement_brut": round(r["analyse"].rendement_brut, 4),
            "prix_max_cf0": r["prix_max_cf0"] and round(r["prix_max_cf0"]),
            "infos_manquantes": n.infos_manquantes, "drapeaux_rouges": n.drapeaux_rouges,
            "badges": r["badges"], "alertes": n.alertes, "loyer_retenu": round(r["loyer"]["retenu"]),
            "ecart_dvf": None if r["ecart_dvf"] is None else round(r["ecart_dvf"], 3),
            "distance_centre_m": None if r["distance_centre_m"] is None else round(r["distance_centre_m"])})
        resultats.append((r, e))
    historique.sauver(hist, hist_path)
    return resume(resultats, ecartees)


def resume(resultats: list, ecartees: list | None = None) -> str:
    ecartees = ecartees or []
    villes = sorted({v for _, v in ecartees})
    note_ecartees = (f"{len(ecartees)} annonces non analysées faute de fiche marché ({', '.join(villes)}) : "
                     "créer la fiche de la commune ou renseigner hypotheses.loyer.") if ecartees else ""
    if not resultats:
        return note_ecartees or "Aucune annonce à analyser (data/annonces/ ne contient que le modèle)."
    nouv = [r for r, e in resultats if e["statut"] == historique.NOUVELLE]
    baisses = [r for r, e in resultats if e["statut"] == historique.BAISSE]
    top = sorted((r for r, _ in resultats if r["note"].classement != "Poubelle"), key=lambda r: -r["note"].total)[:3]
    L = [f"Passage du {date.today().isoformat()} : {len(resultats)} annonces analysées, {len(nouv)} nouvelles, "
         f"{len(baisses)} baisses de prix."]
    for cl in ("À visiter", "À surveiller", "Poubelle"):
        L.append(f"- {cl} : {sum(1 for r, _ in resultats if r['note'].classement == cl)}")
    L.append("Top 3 (hors poubelle) :" if top else "Top 3 : aucun bien hors poubelle.")
    for r in top:
        f = r["annonce"]["faits"]
        L.append(f"- {r['id']} — {f['ville']}, {f['surface']} m², {f['prix']:,} € — {r['note'].total:.0f}/100, "
                 f"CF {r['analyse'].meilleur.cf_apres_impot_mensuel:.0f} €/mois — {r['note'].classement}".replace(",", " "))
    if note_ecartees:
        L.append(note_ecartees)
    for r in baisses:
        L.append(f"- Baisse de prix : {r['id']} ({r['annonce']['faits']['prix']:,} €)".replace(",", " "))
    return "\n".join(L)
