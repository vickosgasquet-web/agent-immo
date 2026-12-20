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


LIBELLES_FAITS = {"adresse_approx": "Adresse", "prix": "Prix affiché (€)", "surface": "Surface (m²)", "pieces": "Pièces",
    "etage": "Étage", "ascenseur": "Ascenseur", "dpe": "DPE", "ges": "GES", "chauffage": "Chauffage",
    "charges_copro_annuelles": "Charges de copro (€/an)", "taxe_fonciere": "Taxe foncière (€/an)", "nb_lots": "Lots de copro",
    "etat": "État", "travaux_mentionnes": "Travaux mentionnés", "exposition": "Exposition", "exterieur": "Extérieur",
    "parking": "Parking", "date_publication": "Publiée le", "occupe": "Vendu loué", "bail_connu": "Bail",
    "annee_construction": "Année de construction", "frais_agence_inclus": "Frais d'agence inclus"}


def fiche_data(a: dict, r: dict) -> dict:
    """Données de la fiche détaillée + entrées du calculateur (mêmes hypothèses que l'analyse)."""
    from dataclasses import asdict
    an, n = r["analyse"], r["note"]
    b = asdict(r["bien"])
    b["travaux_haut"] = None
    return {
        "calc": b,
        "regime": an.meilleur.nom, "impot": round(an.meilleur.impot_moyen), "cf_avant": round(an.meilleur.cf_avant_impot_mensuel, 1),
        "cout": round(an.financement.cout_total), "emprunt": round(an.financement.emprunt), "mens": round(an.financement.mensualite_totale, 2),
        "stress": [[s.nom, round(s.cf_apres_impot_mensuel)] for s in r["stress"]],
        "ref": r["reference_dvf"] and {k: (round(v) if isinstance(v, float) else v) for k, v in r["reference_dvf"].items()},
        "loyer_src": r["loyer"].get("source"), "loyer_fourchette": [r["loyer"].get("bas"), r["loyer"].get("central"), r["loyer"].get("haut")],
        "travaux": r["travaux"], "alertes": n.alertes, "drapeaux": n.drapeaux_rouges, "manquantes": n.infos_manquantes,
        "details_note": {k: round(v, 1) for k, v in n.details.items()},
    }


def donnees(racine: Path = RACINE, partage: bool = False) -> list[dict]:
    hist = json.loads((racine / "data" / "annonces.json").read_text(encoding="utf-8"))["annonces"]
    derniere = max((e.get("premiere_vue") or "") for e in hist.values()) if hist else ""
    from agent.analyse import SansFicheMarche, analyser_annonce
    from agent.config import charger
    h = charger(racine)
    out = []
    for f in sorted((racine / "data" / "annonces").glob("*.yaml")):
        if f.stem == "MODELE":
            continue
        a = yaml.safe_load(f.read_text(encoding="utf-8"))
        fa, src = a["faits"], a.get("source") or {}
        e = hist.get(a["id"], {})
        an = e.get("analyse")
        fd = None
        if an:
            try:
                fd = fiche_data(a, analyser_annonce(a, h, racine))
            except SansFicheMarche:
                fd = None
        faits = {LIBELLES_FAITS[k]: v for k, v in fa.items() if k in LIBELLES_FAITS and v not in (None, "", [])}
        out.append({
            "id": a["id"], "ville": fa["ville"], "quartier": fa.get("quartier"), "titre": fa.get("titre"),
            "prix": fa["prix"], "surface": fa["surface"], "pieces": fa["pieces"], "dpe": fa.get("dpe"),
            "url": src.get("url"), "site": (src.get("site") or "jinka").split(" (")[0],
            "etage": fa.get("etage"), "tf": fa.get("taxe_fonciere"), "copro": fa.get("charges_copro_annuelles"),
            "loue": bool(fa.get("occupe")),
            "photos": [("data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode()) for p in
                       [racine / "data" / "photos" / f"{a['id']}{suf}.jpg" for suf in ("", "-2", "-3", "-4")] if p.exists()],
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
            "faits": faits, "description": fa.get("description"), "fd": fd, "sources": [u for u in [src.get("url"), *(src.get("autres_urls") or [])] if u],
        })
    if partage:
        ids = [d["id"] for d in out if d["classement"] not in ("Poubelle", "Non analysée") or "opportunité" in d["badges"]]
        det = details_partage(racine, ids)
        for d in out:
            d["detail"] = det.get(d["id"])
    return out


CLES_PRIVEES = ("mobilier_par_typo", "revenu_net_mensuel", "credits_en_cours_mensuels", "loyers_existants_mensuels",
                "taux_endettement_max", "ponderation_loyers", "stress_hausse_taux", "stress_baisse_loyer", "stress_vacance_mois")


def hypotheses_page(h) -> dict:
    """Hypothèses intégrées à la page : seulement ce qu'utilise calcul.js, jamais le revenu ni les crédits."""
    from dataclasses import asdict
    return {k: v for k, v in asdict(h).items() if k not in CLES_PRIVEES}


def generer(racine: Path = RACINE, partage: bool = False, sortie: Path | None = None) -> Path:
    d = donnees(racine, partage)
    blob = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    from dataclasses import asdict
    from agent.config import charger
    hyp = hypotheses_page(charger(racine))
    js = Path(__file__).with_name("calcul.js").read_text(encoding="utf-8")
    html = (Path(__file__).with_name("dashboard_modele.html").read_text(encoding="utf-8")
            .replace("__CALCUL_JS__", js).replace("__HYP__", json.dumps(hyp))
            .replace("__DONNEES__", blob).replace("__DATE__", date.today().strftime("%d/%m/%Y")))
    if partage:
        css = (Path(__file__).with_name("rapport_pdf.css")).read_text(encoding="utf-8")
        css = "\n".join(l for l in css.splitlines() if not l.startswith(("@page", "body", "*", "h1", "h2", "p{", "a{", "table", "footer")))
        html = html.replace("</style>", ".detail " + css.replace("\n", "\n.detail ") + "\n.detail{margin-top:6px;font-size:14px}.detail table{border-collapse:collapse;width:100%}.detail td{border-bottom:1px solid var(--line);padding:3px 4px}@media(max-width:600px){.detail .cols{grid-template-columns:1fr;gap:4px}}</style>", 1)
        html = html.replace("Mis à jour le ", "Version à partager — mise à jour le ", 1)
        out = sortie or racine / "docs" / "partage" / f"annonces-{date.today().isoformat()}.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
        return out
    out = racine / "dashboard" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(html, encoding="utf-8")
    exporter_tableur(d, racine)
    return out


ORDRE_TABLEUR = ["À visiter", "À surveiller", "Opportunités à creuser", "Poubelle", "Non analysée", "Retirée", "Masquées"]


def lire_ids(f: Path) -> set[str]:
    """Liste d'identifiants (un par ligne ou séparés par des blancs) ; fichier absent → vide."""
    return set(f.read_text(encoding="utf-8").split()) if f.exists() else set()


def section(a: dict, favoris: set[str], masquees: set[str] = frozenset()) -> str:
    """Même regroupement que le tableau de bord (fonction groupe du modèle HTML)."""
    if a["id"] in masquees:
        return "Masquées"
    c = a["classement"]
    if c == "Poubelle" and ("opportunité" in a["badges"] or a["id"] in favoris):
        return "Opportunités à creuser"
    return c


def exporter_tableur(d: list[dict], racine: Path = RACINE) -> Path:
    """dashboard/tableur.json : une ligne par annonce, lu par le Google Script (google/Code.gs)."""
    favoris = lire_ids(racine / "data" / "favoris.txt")
    masquees = lire_ids(racine / "data" / "masquees.txt")
    lignes = []
    for a in d:
        fd = a.get("fd") or {}
        pmax, prix = a.get("pmax"), a["prix"]
        lignes.append({
            "id": a["id"], "section": section(a, favoris, masquees), "favori": a["id"] in favoris,
            "note": a.get("note"), "ville": a["ville"], "quartier": a.get("quartier"), "titre": a.get("titre"),
            "pieces": a["pieces"], "surface": a["surface"], "prix": prix, "prix_max_cf0": pmax,
            "remise": round(1 - pmax / prix, 3) if pmax and prix else None,
            "cashflow": a.get("cf"), "loyer": a.get("loyer"), "rendement_brut": a.get("rdt"),
            "cout_total": fd.get("cout"), "emprunt": fd.get("emprunt"), "mensualite": fd.get("mens"),
            "dpe": a.get("dpe"), "ecart_dvf": a.get("ecart"), "loue": a["loue"],
            "badges": ", ".join(a["badges"]), "raison": a["raison"], "vue_le": a.get("vue"),
            "nouvelle": a["nouvelle"], "retiree_le": a.get("retiree_le"), "url": a.get("url"), "fiche": a.get("fiche"),
        })
    lignes.sort(key=lambda l: (ORDRE_TABLEUR.index(l["section"]) if l["section"] in ORDRE_TABLEUR else 99,
                               -(l["note"] or 0)))
    ecrire_sheet(lignes, racine)
    out = racine / "dashboard" / "tableur.json"
    out.write_text(json.dumps({"mis_a_jour": date.today().isoformat(), "annonces": lignes},
                              ensure_ascii=False, indent=0), encoding="utf-8")
    return out


# Google Sheet « Agent immo — annonces » (mis à jour par la veille via le connecteur Google Sheets).
SECTIONS_SHEET = ("À visiter", "À surveiller", "Opportunités à creuser")
COLONNES_SHEET = [
    ("Section", "section", None), ("★", "favori", "bool"), ("Nouvelle", "nouvelle", "bool"), ("Note /100", "note", "int"),
    ("Ville", "ville", None), ("Titre", "titre", None), ("Pièces", "pieces", "int"), ("Surface m²", "surface", "num"),
    ("Prix affiché", "prix", "int"), ("Prix max (CF ≥ 0)", "prix_max_cf0", "int"), ("Remise nécessaire", "remise", "num"),
    ("Cash-flow €/mois", "cashflow", "int"), ("Loyer retenu", "loyer", "int"), ("Rendement brut", "rendement_brut", "num"),
    ("Mensualité", "mensualite", "int"), ("DPE", "dpe", None), ("Déjà loué", "loue", "bool"), ("Badges", "badges", None),
    ("Raison", "raison", None), ("Vue le", "vue_le", None), ("Annonce", "url", None),
]


def _cellule(v, f):
    if v is None or v == "":
        return ""
    if f == "bool":
        return "oui" if v else ""
    if f == "int":
        return round(v)
    if f == "num":
        return round(v, 4)
    return " ".join(str(v).split())


def ecrire_sheet(lignes: list[dict], racine: Path = RACINE) -> Path:
    """dashboard/sheet.json : lignes (valeurs typées) des biens à regarder, pour le Google Sheet."""
    rows = [[_cellule(l.get(k), f) for _, k, f in COLONNES_SHEET] for l in lignes if l["section"] in SECTIONS_SHEET]
    out = racine / "dashboard" / "sheet.json"
    out.write_text(json.dumps(rows, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return out
