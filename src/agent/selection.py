"""Favoris ★ et annonces masquées 🗑 choisis sur la page Google (google/page/Code.gs).

La page Google garde la sélection côté serveur (propriétés du script) ; elle la renvoie en JSON avec
`?format=json`. Cette commande la recopie dans le dépôt pour que l'agent en tienne compte :
data/favoris.txt et data/masquees.txt (un identifiant d'annonce par ligne).
Aucune donnée n'est envoyée : simple lecture (GET) de l'adresse rangée dans config/page_google.txt.
"""
from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path

from agent.config import RACINE

ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,99}")


def nettoyer(etat: dict) -> dict[str, list[str]]:
    """Garde seulement des identifiants valides, triés et sans doublon."""
    return {k: sorted({str(i) for i in etat.get(k) or [] if ID.fullmatch(str(i))}) for k in ("fav", "masq")}


def lire(url: str, timeout: int = 60) -> dict[str, list[str]]:
    sep = "&" if "?" in url else "?"
    req = urllib.request.Request(url + sep + "format=json", headers={"User-Agent": "agent-immo"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return nettoyer(json.loads(r.read().decode("utf-8")))


def ecrire(etat: dict[str, list[str]], racine: Path = RACINE) -> None:
    for cle, nom in (("fav", "favoris.txt"), ("masq", "masquees.txt")):
        (racine / "data" / nom).write_text("".join(i + "\n" for i in etat[cle]), encoding="utf-8")


def synchroniser(racine: Path = RACINE) -> dict[str, list[str]]:
    f = racine / "config" / "page_google.txt"
    url = f.read_text(encoding="utf-8").strip() if f.exists() else ""
    if not url.startswith("https://script.google.com/"):
        raise SystemExit("Adresse de la page Google absente : config/page_google.txt")
    etat = lire(url)
    ecrire(etat, racine)
    return etat
