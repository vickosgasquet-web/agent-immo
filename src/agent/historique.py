"""Historique des annonces (data/annonces.json) : statuts dans le temps, baisses de prix, doublons."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

NOUVELLE, VUE, BAISSE, RETIREE = "nouvelle", "vue", "baisse de prix", "retirée"


def charger(chemin: Path) -> dict:
    return json.loads(chemin.read_text(encoding="utf-8")) if chemin.exists() else {"annonces": {}}


def sauver(h: dict, chemin: Path) -> None:
    chemin.write_text(json.dumps(h, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")


def cle_doublon(f: dict) -> tuple:
    """Même commune, même nb de pièces, surface à ±1 m² près (arrondie)."""
    return (str(f["code_insee"]), int(f["pieces"]), round(float(f["surface"])))


def doublons(h: dict, id_: str, f: dict) -> list[str]:
    k = cle_doublon(f)
    res = []
    for autre, e in h["annonces"].items():
        if autre == id_ or e.get("statut") == RETIREE:
            continue
        fa = e.get("cle")
        if fa and fa[0] == k[0] and fa[1] == k[1] and abs(fa[2] - k[2]) <= 1 and abs(e["prix"] - f["prix"]) <= 0.15 * f["prix"]:
            res.append(autre)
    return res


def enregistrer(h: dict, id_: str, f: dict, url: str | None, resultat: dict | None = None, jour: str | None = None) -> dict:
    jour = jour or date.today().isoformat()
    e = h["annonces"].get(id_)
    if e is None:
        e = {"premiere_vue": jour, "evenements": [{"date": jour, "statut": NOUVELLE, "prix": f["prix"]}], "urls": []}
        h["annonces"][id_] = e
        e["statut"] = NOUVELLE
    elif e.get("statut") == RETIREE:
        pass  # reste retirée ; une réapparition sera traitée à l'import (nouvel identifiant)
    elif f["prix"] < e["prix"]:
        e["evenements"].append({"date": jour, "statut": BAISSE, "prix": f["prix"], "ancien_prix": e["prix"]})
        e["statut"] = BAISSE
    elif e["statut"] == NOUVELLE and e["derniere_vue"] != jour:
        e["statut"] = VUE
    if url and url not in e["urls"]:
        e["urls"].append(url)
    e.update(prix=f["prix"], derniere_vue=jour, ville=f["ville"], cle=list(cle_doublon(f)))
    e["doublons_possibles"] = doublons(h, id_, f)
    if resultat:
        e["analyse"] = resultat
    return e


def retirer(h: dict, id_: str, jour: str | None = None) -> None:
    jour = jour or date.today().isoformat()
    e = h["annonces"][id_]
    e["statut"] = RETIREE
    e["evenements"].append({"date": jour, "statut": RETIREE, "prix": e["prix"]})
