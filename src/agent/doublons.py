"""Fusion des doublons stricts (règle anti-erreur n°5) : même bien vu sur plusieurs sites.

Critère : même commune, même nombre de pièces, surface à ±1 m², prix à ±3 %.
On garde l'annonce la plus ancienne (historique), au prix le plus bas, avec toutes les URL en sources.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

from agent.config import RACINE


def meme_bien(a: dict, b: dict) -> bool:
    fa, fb = a["faits"], b["faits"]
    try:
        return (str(fa["code_insee"]) == str(fb["code_insee"]) and int(fa["pieces"]) == int(fb["pieces"])
                and abs(float(fa["surface"]) - float(fb["surface"])) <= 1
                and abs(float(fa["prix"]) - float(fb["prix"])) <= 0.03 * max(float(fa["prix"]), float(fb["prix"])))
    except (TypeError, ValueError, KeyError):
        return False


def fusionner(nouveaux_motif: str, racine: Path = RACINE) -> list[tuple[str, str]]:
    """Fusionne chaque annonce dont l'id contient `nouveaux_motif` dans une annonce existante identique."""
    d = racine / "data" / "annonces"
    toutes = {f.stem: yaml.safe_load(f.read_text(encoding="utf-8")) for f in d.glob("*.yaml") if f.stem != "MODELE"}
    anciennes = {k: v for k, v in toutes.items() if nouveaux_motif not in k}
    hist_p = racine / "data" / "annonces.json"
    hist = json.loads(hist_p.read_text(encoding="utf-8")) if hist_p.exists() else {"annonces": {}}
    fusions = []
    for k, n in sorted(toutes.items()):
        if nouveaux_motif not in k:
            continue
        cible = next((ka for ka, a in anciennes.items() if meme_bien(a, n)), None)
        if not cible:
            continue
        a = anciennes[cible]
        src = a.setdefault("source", {})
        urls = list(src.get("autres_urls") or [])
        for u in [n["source"].get("url"), *(n["source"].get("autres_urls") or [])]:
            if u and u != src.get("url") and u not in urls:
                urls.append(u)
        src["autres_urls"] = urls
        fa, fn = a["faits"], n["faits"]
        for champ in ("dpe", "taxe_fonciere", "charges_copro_annuelles", "lat", "lon", "etage", "ascenseur", "nb_lots"):
            if fa.get(champ) in (None, "") and fn.get(champ) not in (None, ""):
                fa[champ] = fn[champ]  # complète les faits manquants depuis l'autre source
        if float(fn["prix"]) < float(fa["prix"]):
            fa.setdefault("historique_prix", []).append({"date": n["source"].get("date_vue"), "prix": fn["prix"]})
            fa["prix"] = fn["prix"]
        (d / f"{cible}.yaml").write_text(yaml.safe_dump(a, allow_unicode=True, sort_keys=False), encoding="utf-8")
        (d / f"{k}.yaml").unlink()
        (racine / "fiches" / f"{k}.md").unlink(missing_ok=True)
        hist["annonces"].pop(k, None)
        fusions.append((k, cible))
    hist_p.write_text(json.dumps(hist, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    return fusions
