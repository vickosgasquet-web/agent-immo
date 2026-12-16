"""Photo principale des annonces (Figaro Immobilier, Orpi) → vignette data/photos/<id>.jpg (≈ 360 px, versionnée).

L'image est l'og:image publique de la page de l'annonce. Seules les annonces dont une URL est sur un site lisible
sont traitées ; les autres restent sans photo.
"""
from __future__ import annotations

import html as html_mod
import io
import re
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

import yaml

from agent.config import RACINE

SITES = {"immobilier.lefigaro.fr", "www.orpi.com"}
UA = "Mozilla/5.0 (agent-immo; vignette d'annonce)"
LARGEUR = 360


def _get(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def og_image(page: str) -> str | None:
    m = re.search(r'<meta property="og:image" content="([^"]+)"', page)
    return html_mod.unescape(m.group(1)) if m else None


def vignette(octets: bytes) -> bytes:
    from PIL import Image
    im = Image.open(io.BytesIO(octets)).convert("RGB")
    if im.width > LARGEUR:
        im = im.resize((LARGEUR, round(im.height * LARGEUR / im.width)))
    out = io.BytesIO()
    im.save(out, "JPEG", quality=68, optimize=True, progressive=True)
    return out.getvalue()


def recuperer(racine: Path = RACINE, pause: float = 1.0, ids: set[str] | None = None) -> list[str]:
    dossier = racine / "data" / "photos"
    dossier.mkdir(parents=True, exist_ok=True)
    faits = []
    for f in sorted((racine / "data" / "annonces").glob("*.yaml")):
        if f.stem == "MODELE" or (ids and f.stem not in ids) or (dossier / f"{f.stem}.jpg").exists():
            continue
        a = yaml.safe_load(f.read_text(encoding="utf-8"))
        src = a.get("source") or {}
        img = src.get("photo")
        if not img:
            for u in [src.get("url"), *(src.get("autres_urls") or [])]:
                if u and urlparse(u).netloc in SITES:
                    try:
                        img = og_image(_get(u).decode("utf-8", errors="ignore"))
                    except (urllib.error.URLError, TimeoutError):
                        img = None
                    time.sleep(pause)
                    if img:
                        break
        if not img:
            continue
        try:
            (dossier / f"{f.stem}.jpg").write_bytes(vignette(_get(img)))
        except Exception:  # image illisible ou bloquée : on reste sans photo
            continue
        src["photo"] = img
        a["source"] = src
        f.write_text(yaml.safe_dump(a, allow_unicode=True, sort_keys=False), encoding="utf-8")
        faits.append(f.stem)
    return faits


def galerie_urls(page: str, url: str, n: int = 4) -> list[str]:
    """Jusqu'à n photos propres à l'annonce (pas celles des annonces similaires affichées sur la page)."""
    host = urlparse(url).netloc
    if host == "immobilier.lefigaro.fr":
        i = page.find('"photos":')
        if i < 0:
            return []
        m = re.search(r"\[([\d,]+)\]", page[i:i + 400])
        total = len(m.group(1).split(",")) if m else 1
        bases = list(dict.fromkeys(re.findall(r"https://lh3\.googleusercontent\.com/[A-Za-z0-9_\-]+", page[i:])))
        return [b + "=rw-w940-h605-l80" for b in bases[:min(n, total)]]
    if host == "www.orpi.com":
        ref = re.search(r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})/?$", url)
        if not ref:
            return []
        urls = re.findall(r"https://cutjhqvjma\.cloudimg\.io/_prod_/sweepbright-s3/" + ref.group(1) + r"--[^\"'\s?]+\.jpe?g\?[^\"'\s]*", page)
        vus, out = set(), []
        for u in urls:
            b = u.split("?")[0]
            if b not in vus:
                vus.add(b)
                out.append(html_mod.unescape(u))
        return out[:n]
    return []


def recuperer_galeries(ids: set[str], racine: Path = RACINE, n: int = 4, pause: float = 1.0) -> dict[str, int]:
    """Photos 2..n (data/photos/<id>-2.jpg …) pour les annonces demandées ; renvoie {id: nb de photos}."""
    dossier = racine / "data" / "photos"
    dossier.mkdir(parents=True, exist_ok=True)
    res = {}
    for id_ in sorted(ids):
        f = racine / "data" / "annonces" / f"{id_}.yaml"
        if not f.exists() or (dossier / f"{id_}-2.jpg").exists():
            continue
        src = (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("source") or {}
        for u in [src.get("url"), *(src.get("autres_urls") or [])]:
            if not (u and urlparse(u).netloc in SITES):
                continue
            try:
                urls = galerie_urls(_get(u).decode("utf-8", errors="ignore"), u, n)
            except (urllib.error.URLError, TimeoutError):
                continue
            time.sleep(pause)
            k = 1
            for img in urls[1:]:
                try:
                    (dossier / f"{id_}-{k + 1}.jpg").write_bytes(vignette(_get(img)))
                    k += 1
                except Exception:
                    continue
            res[id_] = k
            break
    return res


def ids_galerie(racine: Path = RACINE) -> set[str]:
    """Annonces qui méritent plusieurs photos : non écartées, opportunités, prix bas, favoris (data/favoris.txt)."""
    import json
    h = json.loads((racine / "data" / "annonces.json").read_text(encoding="utf-8"))["annonces"]
    ids = {k for k, e in h.items() if e.get("statut") != "retirée" and (an := e.get("analyse"))
           and (an["classement"] != "Poubelle" or {"opportunité", "prix bas"} & set(an.get("badges", [])))}
    fav = racine / "data" / "favoris.txt"
    if fav.exists():
        ids |= {l.strip() for l in fav.read_text(encoding="utf-8").splitlines() if l.strip()}
    return ids
