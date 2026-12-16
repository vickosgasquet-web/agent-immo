"""Vérifie si les annonces sont encore en ligne (sites lisibles depuis l'environnement) et marque les retirées.

Retirée = la page de l'annonce renvoie 404/410, ou redirige vers une page de liste (plus d'annonce).
Seules les URL des hôtes listés sont testées (les autres sites bloquent ou exigent un compte).
"""
from __future__ import annotations

import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

import yaml

from agent import historique
from agent.config import RACINE

HOTES = {"www.orpi.com", "immobilier.lefigaro.fr", "www.laborieimmobilier.com", "www.accordimmo34.com"}
UA = "Mozilla/5.0 (agent-immo; vérification d'annonce)"


def en_ligne(url: str, timeout: int = 30) -> bool | None:
    """True/False si on peut conclure, None si indéterminé (erreur réseau, blocage)."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            final = r.geturl()
            if urlparse(final).path.rstrip("/") != urlparse(url).path.rstrip("/"):
                return False  # redirection vers une liste ou l'accueil : annonce disparue
            return True
    except urllib.error.HTTPError as e:
        return False if e.code in (404, 410) else None
    except (urllib.error.URLError, TimeoutError):
        return None


def verifier(racine: Path = RACINE, pause: float = 1.0, jour: str | None = None) -> dict:
    jour = jour or date.today().isoformat()
    chemin = racine / "data" / "annonces.json"
    hist = historique.charger(chemin)
    res = {"verifiees": 0, "retirees": [], "indeterminees": 0}
    for f in sorted((racine / "data" / "annonces").glob("*.yaml")):
        if f.stem == "MODELE":
            continue
        a = yaml.safe_load(f.read_text(encoding="utf-8"))
        e = hist["annonces"].get(a["id"])
        if not e or e.get("statut") == historique.RETIREE:
            continue
        src = a.get("source") or {}
        urls = [u for u in [src.get("url"), *(src.get("autres_urls") or [])] if u and urlparse(u).netloc in HOTES]
        if not urls:
            continue
        etats = []
        for u in urls:
            etats.append(en_ligne(u))
            time.sleep(pause)
        res["verifiees"] += 1
        if any(x is True for x in etats):
            continue
        if etats and all(x is False for x in etats):
            historique.retirer(hist, a["id"], jour)
            res["retirees"].append(a["id"])
        else:
            res["indeterminees"] += 1
    historique.sauver(hist, chemin)
    return res
