"""Marque comme « retirées » (probablement vendues) les annonces Jinka absentes de la liste active.

Entrée : un fichier texte avec, une par ligne, les URL ou identifiants Jinka (jinka.fr/ad/<id>) des annonces
ENCORE EN LIGNE dans les alertes, relevés sur la liste complète. Garde-fou : refus si la liste couvre moins de
50 % des annonces connues (liste probablement incomplète → faux retraits).
"""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path

import yaml

from agent import historique
from agent.config import RACINE

RE_JINKA = re.compile(r"jinka\.fr/ad/([0-9a-f-]{36})|^([0-9a-f-]{36})$")


def ids_jinka(texte: str) -> set[str]:
    out = set()
    for l in texte.splitlines():
        m = RE_JINKA.search(l.strip())
        if m:
            out.add(m.group(1) or m.group(2))
    return out


def jinka_de(a: dict) -> str | None:
    src = a.get("source") or {}
    for u in [src.get("url")] + list(src.get("autres_urls") or []):
        m = RE_JINKA.search(str(u or ""))
        if m:
            return m.group(1) or m.group(2)
    return None


def marquer(actives: set[str], racine: Path = RACINE, jour: str | None = None) -> list[str]:
    jour = jour or date.today().isoformat()
    connues = {}
    for f in (racine / "data" / "annonces").glob("*.yaml"):
        if f.stem == "MODELE":
            continue
        a = yaml.safe_load(f.read_text(encoding="utf-8"))
        j = jinka_de(a)
        if j:
            connues[a["id"]] = j
    couvert = len(set(connues.values()) & actives)
    if couvert < 0.5 * len(connues):
        raise ValueError(f"Liste active trop partielle ({couvert}/{len(connues)} annonces connues) : rien n'est marqué.")
    chemin = racine / "data" / "annonces.json"
    hist = historique.charger(chemin)
    retirees = []
    for id_, j in connues.items():
        e = hist["annonces"].get(id_)
        if e and j not in actives and e.get("statut") != historique.RETIREE:
            historique.retirer(hist, id_, jour)
            retirees.append(id_)
    historique.sauver(hist, chemin)
    return retirees
