"""Crédit amortissable à mensualités constantes ; assurance sur capital initial."""
from __future__ import annotations

from dataclasses import dataclass


def mensualite_hors_assurance(capital: float, taux_annuel: float, duree_mois: int) -> float:
    if capital <= 0:
        return 0.0
    if duree_mois <= 0:
        raise ValueError("durée nulle")
    r = taux_annuel / 12
    if r == 0:
        return capital / duree_mois
    return capital * r / (1 - (1 + r) ** -duree_mois)


def assurance_mensuelle(capital: float, taux_assurance_annuel: float) -> float:
    return max(capital, 0.0) * taux_assurance_annuel / 12


def mensualite_totale(capital: float, taux_annuel: float, duree_mois: int,
                      taux_assurance_annuel: float) -> float:
    return (mensualite_hors_assurance(capital, taux_annuel, duree_mois)
            + assurance_mensuelle(capital, taux_assurance_annuel))


def mensualite_pour_un_euro(taux_annuel: float, duree_mois: int, taux_assurance_annuel: float) -> float:
    """Mensualité (assurance incluse) par euro emprunté."""
    return mensualite_totale(1.0, taux_annuel, duree_mois, taux_assurance_annuel)


@dataclass(frozen=True)
class LigneAnnuelle:
    annee: int
    interets: float
    capital_rembourse: float
    capital_restant: float


def tableau_annuel(capital: float, taux_annuel: float, duree_mois: int) -> list[LigneAnnuelle]:
    """Intérêts et capital remboursés par année (agrégation du tableau mensuel)."""
    m = mensualite_hors_assurance(capital, taux_annuel, duree_mois)
    r = taux_annuel / 12
    crd = capital
    lignes: list[LigneAnnuelle] = []
    interets = amort = 0.0
    for mois in range(1, duree_mois + 1):
        i = crd * r
        a = m - i
        crd -= a
        interets += i
        amort += a
        if mois % 12 == 0 or mois == duree_mois:
            lignes.append(LigneAnnuelle((mois - 1) // 12 + 1, interets, amort, max(crd, 0.0)))
            interets = amort = 0.0
    return lignes
