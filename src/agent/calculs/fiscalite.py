"""Fiscalité des revenus locatifs : micro-BIC, LMNP réel, micro-foncier, foncier réel.

Simplifications documentées (prudentes) :
- Revenus constants dans le temps (pas d'indexation des loyers ni des charges).
- LMNP réel : les amortissements ne peuvent pas créer de déficit ; la part non
  utilisée est reportée sans limite (art. 39 C CGI). Un déficit hors amortissements
  est reporté sur les bénéfices LMNP des années suivantes (10 ans, non modélisé
  au-delà de l'horizon).
- Foncier réel : le déficit n'est PAS imputé sur le revenu global (prudent : on
  ignore l'avantage éventuel de 10 700 €).
- Le bénéfice imposable s'ajoute au revenu : on applique le TMI du foyer.
"""
from __future__ import annotations

from dataclasses import dataclass


def impot_micro(recettes: float, abattement: float, tmi: float, ps: float) -> float:
    return max(recettes, 0.0) * (1 - abattement) * (tmi + ps)


@dataclass(frozen=True)
class ResultatReel:
    impots_par_annee: list[float]

    @property
    def annee1(self) -> float:
        return self.impots_par_annee[0]

    @property
    def moyenne(self) -> float:
        return sum(self.impots_par_annee) / len(self.impots_par_annee)


def impot_lmnp_reel(recettes: float, charges_hors_interets: float, interets_par_annee: list[float],
                    amortissement_par_annee: list[float], tmi: float, ps: float) -> ResultatReel:
    """Impôt annuel au réel sur la liste d'années fournie (même longueur pour les 2 listes)."""
    impots: list[float] = []
    amort_reporte = 0.0
    deficit_reporte = 0.0
    for interets, amort in zip(interets_par_annee, amortissement_par_annee):
        resultat = recettes - charges_hors_interets - interets
        # imputation des déficits antérieurs (hors amortissements)
        if resultat < 0:
            deficit_reporte += -resultat
            resultat = 0.0
        else:
            imput = min(resultat, deficit_reporte)
            deficit_reporte -= imput
            resultat -= imput
        dispo = amort + amort_reporte
        utilise = min(resultat, dispo)
        amort_reporte = dispo - utilise
        impots.append((resultat - utilise) * (tmi + ps))
    return ResultatReel(impots)


def impot_foncier_reel(recettes: float, charges_hors_interets: float, interets_par_annee: list[float],
                       tmi: float, ps: float) -> ResultatReel:
    impots: list[float] = []
    deficit = 0.0
    for interets in interets_par_annee:
        r = recettes - charges_hors_interets - interets
        if r < 0:
            deficit += -r
            r = 0.0
        else:
            imput = min(r, deficit)
            deficit -= imput
            r -= imput
        impots.append(r * (tmi + ps))
    return ResultatReel(impots)
