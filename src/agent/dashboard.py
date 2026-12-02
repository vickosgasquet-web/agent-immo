"""Tableau de bord HTML autonome (dashboard/index.html) : annonces classées, filtres, liens annonce + fiche."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import yaml

from agent.config import RACINE

DEPOT_FICHES = "https://github.com/vickosgasquet-web/agent-immo/blob/claude/optimistic-noether-qay5n6/fiches/"


def donnees(racine: Path = RACINE) -> list[dict]:
    hist = json.loads((racine / "data" / "annonces.json").read_text(encoding="utf-8"))["annonces"]
    derniere = max((e.get("premiere_vue") or "") for e in hist.values()) if hist else ""
    out = []
    for f in sorted((racine / "data" / "annonces").glob("*.yaml")):
        if f.stem == "MODELE":
            continue
        a = yaml.safe_load(f.read_text(encoding="utf-8"))
        fa, src = a["faits"], a.get("source") or {}
        e = hist.get(a["id"], {})
        an = e.get("analyse")
        out.append({
            "id": a["id"], "ville": fa["ville"], "quartier": fa.get("quartier"), "titre": fa.get("titre"),
            "prix": fa["prix"], "surface": fa["surface"], "pieces": fa["pieces"], "dpe": fa.get("dpe"),
            "url": src.get("url"), "site": src.get("site"),
            "classement": an["classement"] if an else "Non analysée",
            "raison": an["raison"] if an else "Pas de fiche marché pour cette commune.",
            "note": an and an["note"], "cf": an and an["cashflow"], "rdt": an and an["rendement_brut"],
            "pmax": an and an["prix_max_cf0"], "loyer": an and an.get("loyer_retenu"),
            "ecart": an and an.get("ecart_dvf"), "badges": (an or {}).get("badges", []) + (
                ["baisse de prix"] if e.get("statut") == "baisse de prix" and "baisse de prix" not in (an or {}).get("badges", []) else []),
            "vue": e.get("premiere_vue"), "publiee": str(fa["date_publication"]) if fa.get("date_publication") else None,
            "nouvelle": bool(derniere) and e.get("premiere_vue") == derniere,
            "fiche": DEPOT_FICHES + a["id"] + ".md" if an else None,
        })
    return out


def generer(racine: Path = RACINE) -> Path:
    d = donnees(racine)
    blob = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = (Path(__file__).with_name("dashboard_modele.html").read_text(encoding="utf-8")
            .replace("__DONNEES__", blob).replace("__DATE__", date.today().strftime("%d/%m/%Y")))
    out = racine / "dashboard" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return out
