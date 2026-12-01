"""Synthèse DVF d'une commune → dictionnaire prêt à écrire dans data/marches/<ville>.yaml."""
from __future__ import annotations

from datetime import date
from pathlib import Path

from agent.marche import dvf

TYPOS = ["T1", "T2", "T3", "T4+"]
ANNEAUX = [(0, 600, "hypercentre (< 600 m)"), (600, 1500, "péricentre (600 m – 1,5 km)"),
           (1500, 99_000, "périphérie (> 1,5 km)")]


def _r(x: float | None, nd: int = 0):
    return None if x is None else round(x, nd) if nd else round(x)


def _s(ventes: list[dvf.Vente]) -> dict:
    s = dvf.stats(ventes)
    return {"n": s.n, "mediane_eur_m2": _r(s.mediane_m2), "q1_eur_m2": _r(s.q1_m2), "q3_eur_m2": _r(s.q3_m2),
            "mediane_prix": _r(s.mediane_prix), "mediane_surface": _r(s.mediane_surface, 1)}


def synthese(code_insee: str, ventes: list[dvf.Vente], centre: tuple[float, float] | None = None) -> dict:
    annees = sorted({v.annee for v in ventes})
    der = annees[-1]
    recent = [v for v in ventes if v.annee >= der - 1]
    ancien = [v for v in ventes if v.annee <= annees[0] + 1]
    par_annee = {a: _s([v for v in ventes if v.annee == a]) for a in annees}

    def evo(a1: int, a2: int) -> float | None:
        e = dvf.evolution(par_annee[a1]["mediane_eur_m2"], par_annee[a2]["mediane_eur_m2"])
        return None if e is None else round(e, 3)

    out: dict = {
        "source": f"DVF géolocalisées (Etalab/DGFiP), files.data.gouv.fr/geo-dvf/latest, commune {code_insee}",
        "genere_le": date.today().isoformat(),
        "filtre": "ventes d'un seul appartement ancien (hors VEFA), 9–200 m², 300–10 000 €/m², dépendances tolérées",
        "periode": f"{annees[0]}–{der}",
        "par_annee": par_annee,
        "evolution_mediane": {"1_an": evo(der - 1, der), "3_ans": evo(der - 3, der), f"{der - annees[0]}_ans": evo(annees[0], der)},
        f"par_typologie_{der - 1}_{der}": {t: _s([v for v in recent if v.typologie == t]) for t in TYPOS},
        f"par_typologie_{annees[0]}_{annees[0] + 1}": {t: _s([v for v in ancien if v.typologie == t]) for t in TYPOS},
    }
    if centre:
        anneaux = {}
        for dmin, dmax, nom in ANNEAUX:
            zone = [v for v in recent if v.lat is not None and dmin <= dvf.distance_m(*centre, v.lat, v.lon) < dmax]
            anneaux[nom] = {"tous": _s(zone), **{t: _s([v for v in zone if v.typologie == t]) for t in ["T1", "T2", "T3"]}}
        out[f"par_distance_au_centre_{der - 1}_{der}"] = {"centre": list(centre), "zones": anneaux}
    return out


def depuis_cache(code_insee: str, annees: list[int], racine: Path) -> list[dvf.Vente]:
    lignes = dvf.telecharger(code_insee, annees, racine / "data" / "cache")
    ventes = dvf.filtrer(lignes)
    dvf.ecrire(ventes, racine / "data" / "dvf" / f"{code_insee}.csv")
    return ventes
