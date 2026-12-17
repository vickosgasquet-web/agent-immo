"""Veille Orpi : lecture polie des annonces de vente d'appartements d'une ville sur orpi.com.

Lecture comme un humain (pages publiques, pause entre requêtes, volume limité) — pas de contournement.
Seules les données écrites dans l'annonce sont reprises ; le reste reste null (règle anti-erreur n°1).
"""
from __future__ import annotations

import html as html_mod
import re
import time
import urllib.error
import urllib.request
from datetime import date

BASE = "https://www.orpi.com"
UA = "Mozilla/5.0 (agent-immo; lecture personnelle d'annonces)"
RE_LIEN = re.compile(r"/annonce-vente-appartement-[a-z0-9-]+-{cp}-[0-9a-f-]{{36}}/")


def _get(url: str, timeout: int = 30) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "fr-FR"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="ignore")


def texte(page: str) -> str:
    body = re.sub(r"<script.*?</script>|<style.*?</style>", "", page, flags=re.S)
    return re.sub(r"\s+", " ", html_mod.unescape(re.sub("<[^>]+>", " ", body)))


def _nombre(s: str | None) -> float | None:
    if not s:
        return None
    s = s.replace(" ", "").replace("\xa0", "").replace(" ", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def liens(slug_ville: str, cp: str, pages: int = 6, pause: float = 1.5) -> list[str]:
    vus: list[str] = []
    rx = re.compile(RE_LIEN.pattern.format(cp=cp))
    for p in range(1, pages + 1):
        url = f"{BASE}/annonces-immobilieres-{slug_ville}/vente-appartement/" + (f"?page={p}" if p > 1 else "")
        try:
            page = _get(url)
        except urllib.error.HTTPError:  # page au-delà de la dernière
            break
        nouveaux = [l for l in dict.fromkeys(rx.findall(page)) if BASE + l not in vus]
        if not nouveaux:
            break
        vus += [BASE + l for l in nouveaux]
        time.sleep(pause)
    return vus


def extraire(page: str, url: str) -> dict:
    t = texte(page)
    m = re.search(r"Appartement à vendre (\d+) pièces? • ([\d,\s]+) m 2 • ([^•]+?) • ([\d\s ]+) €", t)
    pieces = int(m.group(1)) if m else None
    surface = _nombre(m.group(2)) if m else None
    ville = m.group(3).strip() if m else None
    prix = _nombre(m.group(4)) if m else None
    lots = re.search(r"Copropriété de (\d+) lots", t)
    charges = re.search(r"Charges annuelles : ([\d\s ]+) €", t)
    etage = re.search(r"Étage (\d+)", t)
    dpe = re.search(r"(?:Classe énergie|consommation énergétique excessive : classe|classe énergie) ([A-G])\b", t)
    desc = re.search(r"L'avis de l'agent (.*?)(?:Les informations sur les risques|Mentions légales)", t)
    description = desc.group(1).strip()[:900] if desc else None
    tags = [x for x in ("Bien d'investissement", "À rafraîchir", "À rénover", "Prix revisité", "Coup de cœur", "Exclusivité") if x in t[:6000]]
    d = (description or "").lower()
    occupe = bool(re.search(r"\bloué\b|locataire en place|vendu loué|bail en cours", d))
    bail = None
    if occupe:
        mb = re.search(r"(loyer[^.]{0,80}?\d[\d\s]*\s*€[^.]{0,40})", d)
        bail = mb.group(1) if mb else "vendu loué (loyer non indiqué)"
    return {
        "titre": f"Appartement {pieces} pièces {surface:g} m² - {ville}" if pieces and surface and ville else None,
        "ville": ville, "prix": prix, "surface": surface, "pieces": pieces,
        "etage": int(etage.group(1)) if etage else None,
        "ascenseur": False if "sans ascenseur" in d else (True if "avec ascenseur" in d else None),
        "dpe": dpe.group(1) if dpe else None,
        "chauffage": "individuel électrique" if "Chauffage individuel Électricité" in t else None,
        "charges_copro_annuelles": _nombre(charges.group(1)) if charges else None,
        "nb_lots": int(lots.group(1)) if lots else None,
        "etat": ", ".join(t2 for t2 in tags if t2 in ("À rafraîchir", "À rénover")) or None,
        "occupe": occupe, "bail_connu": bail,
        "prix_revise": "Prix revisité" in tags,
        "description": description, "url": url,
    }


def annonce_yaml(e: dict, code_insee: str, id_: str) -> dict:
    """Convertit une extraction Orpi au format data/annonces (MODELE.yaml)."""
    return {
        "id": id_,
        "source": {"url": e["url"], "site": "orpi (veille web)", "date_vue": date.today().isoformat(), "autres_urls": []},
        "faits": {
            "titre": e["titre"], "ville": e["ville"], "code_insee": code_insee, "quartier": None, "adresse_approx": None,
            "lat": None, "lon": None, "prix": e["prix"], "frais_agence_inclus": True, "frais_agence": None,
            "surface": e["surface"], "pieces": e["pieces"], "etage": e["etage"], "ascenseur": e["ascenseur"],
            "dpe": e["dpe"], "ges": None, "chauffage": e["chauffage"], "charges_copro_annuelles": e["charges_copro_annuelles"],
            "taxe_fonciere": None, "nb_lots": e["nb_lots"], "etat": e["etat"], "travaux_mentionnes": None,
            "exposition": None, "exterieur": None, "parking": None, "date_publication": None,
            "historique_prix": [], "type_vente": "classique", "occupe": e["occupe"], "bail_connu": e["bail_connu"],
            "description": (("[Orpi : prix revisité] " if e["prix_revise"] else "") + (e["description"] or "")) or None,
        },
        "hypotheses": {}, "evaluation": {},
    }


def importer(racine, slug_ville: str = "beziers", cp: str = "34500", code_insee: str = "34032",
             prix_max: float = 130_000, pages: int = 6, pause: float = 1.5) -> list[str]:
    """Écrit data/annonces/<ville>-<date>-orpi-NN.yaml pour les annonces nouvelles ≤ prix_max. Renvoie les ids."""
    import yaml
    dossier = racine / "data" / "annonces"
    connues = set()
    for f in dossier.glob("*.yaml"):
        src = (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("source") or {}
        connues |= {src.get("url")} | set(src.get("autres_urls") or [])
    jour = date.today().strftime("%Y%m%d")
    n = max((int(f.stem.rsplit("-", 1)[1]) for f in dossier.glob(f"{slug_ville}-{jour}-orpi-*.yaml")), default=0)  # jamais réutiliser un numéro
    ecrits = []
    for url in liens(slug_ville, cp, pages, pause):
        if url in connues:
            continue
        try:
            e = extraire(_get(url), url)
        except urllib.error.URLError:
            continue
        time.sleep(pause)
        if not (e["prix"] and e["surface"] and e["pieces"]) or e["prix"] > prix_max:
            continue
        n += 1
        id_ = f"{slug_ville}-{jour}-orpi-{n:02d}"
        (dossier / f"{id_}.yaml").write_text(yaml.safe_dump(annonce_yaml(e, code_insee, id_), allow_unicode=True,
                                                            sort_keys=False), encoding="utf-8")
        ecrits.append(id_)
    return ecrits
