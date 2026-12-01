"""Grille de notation /100, filtres éliminatoires et classement (CLAUDE.md, validée le 2026-12-01)."""
from __future__ import annotations

from dataclasses import dataclass, field

A_VISITER, A_SURVEILLER, POUBELLE = "À visiter", "À surveiller", "Poubelle"


def interpoler(x: float, paliers: list[tuple[float, float]]) -> float:
    """Interpolation linéaire ; paliers triés par x croissant, bornés aux extrémités."""
    if x <= paliers[0][0]:
        return paliers[0][1]
    if x >= paliers[-1][0]:
        return paliers[-1][1]
    for (x0, y0), (x1, y1) in zip(paliers, paliers[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    raise AssertionError


def score_cashflow(cf: float) -> float:
    return interpoler(cf, [(-50, 0), (-25, 6), (0, 12), (50, 17), (100, 21), (150, 25)])


def score_stress(cfs: list[float]) -> float:
    return sum(2.5 if c >= 0 else 1.0 if c >= -50 else 0.0 for c in cfs)


def score_prix_dvf(ecart: float | None) -> float:
    """ecart = (prix + travaux)/m² / médiane DVF − 1 (négatif = décote). Inconnu → 0 (prudent)."""
    if ecart is None:
        return 0.0
    return interpoler(-ecart, [(-0.10, 0), (-0.05, 3), (0, 6), (0.05, 9), (0.10, 12), (0.15, 15)])


DPE_POINTS = {"A": 6, "B": 6, "C": 6, "D": 5, "E": 3, "F": 1, "G": 0}


def score_dpe_travaux(dpe: str | None, travaux: float, prix: float, confiance: str) -> float:
    pts = DPE_POINTS.get((dpe or "").upper(), 0)  # DPE inconnu → 0 (prudent)
    ratio = travaux / prix if prix else 1
    if confiance == "faible" or ratio > 0.20:
        t = 0
    elif ratio < 0.05:
        t = 4
    elif ratio <= 0.10:
        t = 3
    else:
        t = 1
    return pts + t


def score_copro(charges_m2_an: float | None, travaux_votes: bool | None, sante: int | None, pv_ag: bool) -> float:
    c = 0 if charges_m2_an is None else 2 if charges_m2_an <= 20 else 1 if charges_m2_an <= 35 else 0
    t = 2 if travaux_votes is False else 0  # inconnu → 0
    s = sante if sante is not None else 0
    total = c + t + min(max(s, 0), 1)
    return min(total, 2) if not pv_ag else total


def score_liquidite(pieces: int, etage: int | None, ascenseur: bool | None, emplacement: int) -> float:
    typo = 2 if pieces in (2, 3) else 1
    etg = 1 if (ascenseur or (etage is not None and etage <= 2)) else 0
    return typo + etg + min(max(emplacement, 0), 2)


PENALITES = {"ppri_bleu": 5, "qpv": 5, "nuisance": 3, "argile_fort_rdc": 3, "submersion": 5}


def penalite(flags: list[str]) -> float:
    return -min(sum(PENALITES[f] for f in flags if f in PENALITES), 15)


@dataclass
class Note:
    details: dict[str, float]
    total: float
    eliminatoire: str | None
    infos_manquantes: list[str]
    drapeaux_rouges: list[str]
    classement: str = ""
    raison: str = ""
    alertes: list[str] = field(default_factory=list)


def classer(n: Note, baisse_prix_probable: bool = False, offre_max: float | None = None, prix: float | None = None) -> Note:
    if n.eliminatoire:
        n.classement, n.raison = POUBELLE, n.eliminatoire
    elif offre_max is not None:
        n.classement = A_SURVEILLER
        n.raison = (f"À négocier : cash-flow ≥ 0 si achat ≤ {offre_max:,.0f} € ({offre_max / prix - 1:+.0%} vs affiché) ; "
                    f"note {n.total:.0f}/100").replace(",", " ") + (
                    f" ; infos manquantes : {', '.join(n.infos_manquantes)}" if n.infos_manquantes else "") + "."
    elif n.total < 55:
        n.classement, n.raison = POUBELLE, f"Note {n.total:.0f}/100 < 55."
    elif n.total >= 70 and not n.drapeaux_rouges and not n.infos_manquantes:
        n.classement, n.raison = A_VISITER, f"Note {n.total:.0f}/100, aucun drapeau rouge, infos clés connues."
    else:
        motifs = []
        if n.total < 70:
            motifs.append(f"note {n.total:.0f}/100")
        if n.infos_manquantes:
            motifs.append("infos manquantes : " + ", ".join(n.infos_manquantes))
        if n.drapeaux_rouges:
            motifs.append("drapeaux rouges : " + ", ".join(n.drapeaux_rouges))
        if baisse_prix_probable:
            motifs.append("baisse de prix probable")
        n.classement, n.raison = A_SURVEILLER, " ; ".join(motifs) + "."
    return n
