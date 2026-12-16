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
