"""Veille Figaro Immobilier (agrégateur d'agences) : appartements à vendre d'une ville sous un prix maximal.

Lecture polie (pause entre requêtes, pages publiques). Seules les données affichées sont reprises (null sinon).
Coordonnées : reprises seulement si précises (≥ 3 décimales) — sinon c'est le centre de la commune.
"""
from __future__ import annotations

import json
import re
import time
import urllib.error
from datetime import date

from agent.veille.orpi import _get, _nombre, texte

BASE = "https://immobilier.lefigaro.fr"


def _jsonld(page: str) -> list[dict]:
    out = []
    for b in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', page, re.S):
        try:
            out.append(json.loads(b))
        except json.JSONDecodeError:
            pass
    return out


def _precis(x) -> float | None:
    if x is None:
        return None
    s = str(x)
    return float(x) if "." in s and len(s.split(".")[1]) >= 3 else None


def liste(slug: str, prix_max: int, pages: int = 8, pause: float = 1.5) -> dict[str, dict]:
    """{url: {lat, lon, surface}} des annonces de la recherche (toutes pages)."""
    res: dict[str, dict] = {}
    for p in range(1, pages + 1):
        url = f"{BASE}/annonces/immobilier-vente-appartement-{slug}.html?priceMax={prix_max}" + (f"&page={p}" if p > 1 else "")
        try:
            page = _get(url)
        except urllib.error.HTTPError:
            break
        avant = len(res)
        for j in _jsonld(page):
            if j.get("@type") == "SingleFamilyResidence" and j.get("url"):
                g = j.get("geo") or {}
                res.setdefault(j["url"], {"lat": _precis(g.get("latitude")), "lon": _precis(g.get("longitude")),
                                          "surface": (j.get("floorSize") or {}).get("value")})
        if len(res) == avant:
            break
        time.sleep(pause)
    return res


def extraire(page: str, url: str, meta: dict) -> dict:
    t = texte(page)
    m = re.search(r"Vente appartement (\d+) pièces? ([\d,.]+) m² à ([^,(]+?) \((\d{5})\), ([\d\s ]+) €", t)
    tf = re.search(r"Taxe foncière ([\d\s ]+) €", t)
    dpe = re.search(r"Bilan énergie du bien ([A-G])\b", t)
    desc = re.search(r"Description (.*?)(?: … Voir la suite| Voir la suite|Contacter l'annonceur)", t)
    atouts = re.search(r"Les atouts du bien (.*?) Caractéristiques", t)
    car = re.search(r"Caractéristiques (.*?) Voir to", t)
    d = (desc.group(1) if desc else "").strip()
    dl = d.lower()
    etage = re.search(r"(\d+)(?:e|ème|er) étage|(premier|deuxième|troisième|quatrième|dernier) étage", dl)
    mots = {"premier": 1, "deuxième": 2, "troisième": 3, "quatrième": 4}
    et = None
    if etage:
        et = int(etage.group(1)) if etage.group(1) else mots.get(etage.group(2))
    occupe = bool(re.search(r"\bloué\b|locataire en place|vendu loué|bail en cours", dl))
    bail = None
    if occupe:
        mb = re.search(r"(loyer[^.]{0,80}?\d[\d\s]*\s*€[^.]{0,40})", dl)
        bail = mb.group(1) if mb else "vendu loué (loyer non indiqué)"
    a = (atouts.group(1) if atouts else "") + " " + (car.group(1) if car else "")
    return {
        "titre": f"Appartement {m.group(1)} pièces {m.group(2)} m² - {m.group(3).strip()}" if m else None,
        "ville": m.group(3).strip().replace("Beziers", "Béziers") if m else None,
        "prix": _nombre(m.group(5)) if m else None, "surface": _nombre(m.group(2)) if m else meta.get("surface"),
        "pieces": int(m.group(1)) if m else None, "etage": et,
        "ascenseur": True if "Ascenseur" in a or "avec ascenseur" in dl else (False if "sans ascenseur" in dl else None),
        "dpe": dpe.group(1) if dpe else None, "taxe_fonciere": _nombre(tf.group(1)) if tf else None,
        "parking": "Parking" in a or None, "exterieur": ", ".join(x for x in ("Terrasse", "Balcon", "Jardin") if x in a) or None,
        "occupe": occupe, "bail_connu": bail, "description": d[:900] or None,
        "lat": meta.get("lat"), "lon": meta.get("lon"), "url": url,
    }


def annonce_yaml(e: dict, code_insee: str, id_: str) -> dict:
    return {
        "id": id_,
        "source": {"url": e["url"], "site": "figaro immobilier (veille web)", "date_vue": date.today().isoformat(), "autres_urls": []},
        "faits": {
            "titre": e["titre"], "ville": e["ville"], "code_insee": code_insee, "quartier": None, "adresse_approx": None,
            "lat": e["lat"], "lon": e["lon"], "prix": e["prix"], "frais_agence_inclus": True, "frais_agence": None,
            "surface": e["surface"], "pieces": e["pieces"], "etage": e["etage"], "ascenseur": e["ascenseur"],
            "dpe": e["dpe"], "ges": None, "chauffage": None, "charges_copro_annuelles": None, "taxe_fonciere": e["taxe_fonciere"],
            "nb_lots": None, "etat": None, "travaux_mentionnes": None, "exposition": None, "exterieur": e["exterieur"],
            "parking": e["parking"], "date_publication": None, "historique_prix": [], "type_vente": "classique",
            "occupe": e["occupe"], "bail_connu": e["bail_connu"], "description": e["description"],
        },
        "hypotheses": {}, "evaluation": {},
    }


def importer(racine, slug: str = "beziers+34500", ville: str = "beziers", code_insee: str = "34032",
             prix_max: int = 90_000, pause: float = 1.5) -> list[str]:
    import yaml
    dossier = racine / "data" / "annonces"
    connues = set()
    for f in dossier.glob("*.yaml"):
        src = (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("source") or {}
        connues |= {src.get("url")} | set(src.get("autres_urls") or [])
    jour = date.today().strftime("%Y%m%d")
    n = max((int(f.stem.rsplit("-", 1)[1]) for f in dossier.glob(f"{ville}-{jour}-figaro-*.yaml")), default=0)  # jamais réutiliser un numéro
    ecrits = []
    for url, meta in liste(slug, prix_max, pause=pause).items():
        if url in connues:
            continue
        try:
            e = extraire(_get(url), url, meta)
        except urllib.error.URLError:
            continue
        time.sleep(pause)
        if not (e["prix"] and e["surface"] and e["pieces"]) or e["prix"] > prix_max:
            continue
        n += 1
        id_ = f"{ville}-{jour}-figaro-{n:02d}"
        (dossier / f"{id_}.yaml").write_text(yaml.safe_dump(annonce_yaml(e, code_insee, id_), allow_unicode=True,
                                                            sort_keys=False), encoding="utf-8")
        ecrits.append(id_)
    return ecrits
