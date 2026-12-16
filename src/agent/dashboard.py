"""Tableau de bord HTML autonome (dashboard/index.html) : annonces classées, filtres, liens annonce + fiche."""
from __future__ import annotations

import base64
import json
from datetime import date
from pathlib import Path

import yaml

from agent.config import RACINE

DEPOT_FICHES = "https://github.com/vickosgasquet-web/agent-immo/blob/claude/optimistic-noether-qay5n6/fiches/"


def details_partage(racine: Path, ids: list[str]) -> dict[str, str]:
    """Fiche d'analyse HTML intégrée (version à partager, sans lien GitHub)."""
    from agent.analyse import analyser_annonce, charger_annonce
    from agent.config import charger
    from agent.rapport_pdf import fiche_bien
    h = charger(racine)
    out = {}
    for i in ids:
        r = analyser_annonce(charger_annonce(racine / "data" / "annonces" / f"{i}.yaml"), h, racine)
        out[i] = fiche_bien(r, 0, lien_fiche=False)
    return out


def donnees(racine: Path = RACINE, partage: bool = False) -> list[dict]:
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
            "url": src.get("url"), "site": (src.get("site") or "jinka").split(" (")[0],
            "etage": fa.get("etage"), "tf": fa.get("taxe_fonciere"), "copro": fa.get("charges_copro_annuelles"),
            "loue": bool(fa.get("occupe")),
            "photo": ("data:image/jpeg;base64," + base64.b64encode((racine / "data" / "photos" / f"{a['id']}.jpg").read_bytes()).decode())
                     if (racine / "data" / "photos" / f"{a['id']}.jpg").exists() else None,
            "classement": "Retirée" if e.get("statut") == "retirée" else (an["classement"] if an else "Non analysée"),
            "retiree_le": next((ev["date"] for ev in reversed(e.get("evenements", [])) if ev.get("statut") == "retirée"), None),
            "raison": an["raison"] if an else "Pas de fiche marché pour cette commune.",
            "note": an and an["note"], "cf": an and an["cashflow"], "rdt": an and an["rendement_brut"],
            "pmax": an and an["prix_max_cf0"], "loyer": an and an.get("loyer_retenu"),
            "ecart": an and an.get("ecart_dvf"), "badges": (an or {}).get("badges", []) + (
                ["baisse de prix"] if e.get("statut") == "baisse de prix" and "baisse de prix" not in (an or {}).get("badges", []) else []),
            "vue": e.get("premiere_vue"), "publiee": str(fa["date_publication"]) if fa.get("date_publication") else None,
            "nouvelle": bool(derniere) and e.get("premiere_vue") == derniere,
            "fiche": DEPOT_FICHES + a["id"] + ".md" if an and not partage else None,
        })
    if partage:
        ids = [d["id"] for d in out if d["classement"] not in ("Poubelle", "Non analysée") or "opportunité" in d["badges"]]
        det = details_partage(racine, ids)
        for d in out:
            d["detail"] = det.get(d["id"])
    return out


def generer(racine: Path = RACINE, partage: bool = False) -> Path:
    d = donnees(racine, partage)
    blob = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = (Path(__file__).with_name("dashboard_modele.html").read_text(encoding="utf-8")
            .replace("__DONNEES__", blob).replace("__DATE__", date.today().strftime("%d/%m/%Y")))
    if partage:
        css = (Path(__file__).with_name("rapport_pdf.css")).read_text(encoding="utf-8")
        css = "\n".join(l for l in css.splitlines() if not l.startswith(("@page", "body", "*", "h1", "h2", "p{", "a{", "table", "footer")))
        html = html.replace("</style>", ".detail " + css.replace("\n", "\n.detail ") + "\n.detail{margin-top:6px;font-size:14px}.detail table{border-collapse:collapse;width:100%}.detail td{border-bottom:1px solid var(--line);padding:3px 4px}@media(max-width:600px){.detail .cols{grid-template-columns:1fr;gap:4px}}</style>", 1)
        html = html.replace("Mis à jour le ", "Version à partager — mise à jour le ", 1)
        out = racine / "docs" / "partage" / f"annonces-{date.today().isoformat()}.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
        return out
    out = racine / "dashboard" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return out
