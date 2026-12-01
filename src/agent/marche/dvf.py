"""Ventes réelles DVF (geo-dvf, data.gouv.fr) : filtrage des ventes d'appartements anciens et statistiques.

Source : https://files.data.gouv.fr/geo-dvf/latest/csv/<annee>/communes/<dep>/<code_insee>.csv
(Etalab, DGFiP — Demandes de valeurs foncières géolocalisées).

Règles de filtrage (documentées, testées) :
- nature_mutation == « Vente » (on exclut VEFA/neuf, adjudications, échanges) ;
- la mutation contient exactement UN appartement distinct et aucune maison ni local
  (les dépendances — caves, parkings — sont tolérées, elles gonflent légèrement le prix) ;
- surface réelle bâtie 9–200 m², prix/m² 300–10 000 € (élimine erreurs et ventes symboliques) ;
- nombre de pièces principales >= 1.
"""
from __future__ import annotations

import csv
import math
import statistics
import urllib.request
from dataclasses import asdict, dataclass, fields
from pathlib import Path

URL = "https://files.data.gouv.fr/geo-dvf/latest/csv/{annee}/communes/{dep}/{code}.csv"
SURFACE_MIN, SURFACE_MAX = 9.0, 200.0
PRIX_M2_MIN, PRIX_M2_MAX = 300.0, 10_000.0


@dataclass(frozen=True)
class Vente:
    date: str
    prix: float
    surface: float
    pieces: int
    lat: float | None
    lon: float | None
    section: str
    voie: str

    @property
    def prix_m2(self) -> float:
        return self.prix / self.surface

    @property
    def annee(self) -> int:
        return int(self.date[:4])

    @property
    def typologie(self) -> str:
        return typologie(self.pieces)


def typologie(pieces: int) -> str:
    return "T1" if pieces <= 1 else "T2" if pieces == 2 else "T3" if pieces == 3 else "T4+"


def _float(x: str) -> float | None:
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def filtrer(lignes: list[dict]) -> list[Vente]:
    mutations: dict[str, list[dict]] = {}
    for l in lignes:
        mutations.setdefault(l["id_mutation"], []).append(l)
    ventes: list[Vente] = []
    for rows in mutations.values():
        r0 = rows[0]
        if r0["nature_mutation"] != "Vente":
            continue
        types = {r["type_local"] for r in rows if r["type_local"]}
        if types & {"Maison", "Local industriel. commercial ou assimilé"}:
            continue
        apparts = {(r["id_parcelle"], r["lot1_numero"], r["surface_reelle_bati"], r["nombre_pieces_principales"])
                   for r in rows if r["type_local"] == "Appartement"}
        if len(apparts) != 1:
            continue
        a = next(r for r in rows if r["type_local"] == "Appartement")
        prix, surface = _float(r0["valeur_fonciere"]), _float(a["surface_reelle_bati"])
        pieces = int(_float(a["nombre_pieces_principales"]) or 0)
        if not prix or not surface or pieces < 1:
            continue
        if not (SURFACE_MIN <= surface <= SURFACE_MAX and PRIX_M2_MIN <= prix / surface <= PRIX_M2_MAX):
            continue
        ventes.append(Vente(date=r0["date_mutation"], prix=prix, surface=surface, pieces=pieces,
                            lat=_float(a["latitude"]), lon=_float(a["longitude"]),
                            section=a["id_parcelle"][8:10], voie=a["adresse_nom_voie"]))
    return sorted(ventes, key=lambda v: v.date)


def telecharger(code_insee: str, annees: list[int], cache: Path) -> list[dict]:
    cache.mkdir(parents=True, exist_ok=True)
    lignes: list[dict] = []
    for an in annees:
        f = cache / f"{code_insee}_{an}.csv"
        if not f.exists():
            urllib.request.urlretrieve(URL.format(annee=an, dep=code_insee[:2], code=code_insee), f)
        with f.open(encoding="utf-8") as fh:
            lignes += list(csv.DictReader(fh))
    return lignes


def ecrire(ventes: list[Vente], chemin: Path) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    noms = [f.name for f in fields(Vente)]
    with chemin.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=noms)
        w.writeheader()
        for v in ventes:
            w.writerow(asdict(v))


def lire(chemin: Path) -> list[Vente]:
    with chemin.open(encoding="utf-8") as fh:
        return [Vente(date=r["date"], prix=float(r["prix"]), surface=float(r["surface"]), pieces=int(r["pieces"]),
                      lat=_float(r["lat"]), lon=_float(r["lon"]), section=r["section"], voie=r["voie"])
                for r in csv.DictReader(fh)]


@dataclass(frozen=True)
class Stats:
    n: int
    mediane_m2: float | None
    q1_m2: float | None
    q3_m2: float | None
    mediane_prix: float | None
    mediane_surface: float | None


def stats(ventes: list[Vente]) -> Stats:
    if not ventes:
        return Stats(0, None, None, None, None, None)
    m2 = [v.prix_m2 for v in ventes]
    q = statistics.quantiles(m2, n=4, method="inclusive") if len(m2) >= 2 else [m2[0]] * 3
    return Stats(len(ventes), statistics.median(m2), q[0], q[2],
                 statistics.median(v.prix for v in ventes), statistics.median(v.surface for v in ventes))


def distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6_371_000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def autour(ventes: list[Vente], lat: float, lon: float, rayon_m: float = 500, typo: str | None = None,
           depuis: str = "0000") -> list[Vente]:
    """Ventes dans un rayon donné (comparables pour une annonce)."""
    return [v for v in ventes if v.lat is not None and v.lon is not None and v.date >= depuis
            and (typo is None or v.typologie == typo) and distance_m(lat, lon, v.lat, v.lon) <= rayon_m]


def evolution(avant: float | None, apres: float | None) -> float | None:
    if not avant or apres is None:
        return None
    return apres / avant - 1
