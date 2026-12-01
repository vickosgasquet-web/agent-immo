"""Tests de résistance obligatoires : chaque test est appliqué seul au scénario central.

Critère : cash-flow mensuel APRÈS impôt (meilleur régime) >= 0.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

from agent.calculs.cashflow import Analyse, Bien, analyser, financement
from agent.config import Hypotheses


@dataclass(frozen=True)
class ResultatStress:
    nom: str
    cf_apres_impot_mensuel: float

    @property
    def tient(self) -> bool:
        return self.cf_apres_impot_mensuel >= 0


def executer_stress(bien: Bien, h: Hypotheses) -> list[ResultatStress]:
    scenarios: list[tuple[str, Analyse]] = [
        (f"Taux +{h.stress_hausse_taux * 100:.0f} pt",
         analyser(bien, h.avec(taux_credit=h.taux_credit + h.stress_hausse_taux))),
        (f"Loyer -{h.stress_baisse_loyer * 100:.0f} %",
         analyser(replace(bien, loyer_mensuel=bien.loyer_mensuel * (1 - h.stress_baisse_loyer)), h)),
        (f"Vacance {h.stress_vacance_mois:g} mois/an",
         analyser(replace(bien, vacance_mois=max(bien.vacance_mois, h.stress_vacance_mois)), h)),
    ]
    travaux_haut = bien.travaux_haut if bien.travaux_haut is not None else bien.travaux
    # Le dépassement de travaux est emprunté (apport figé au niveau central) : prudent.
    apport_central = financement(bien, h).apport
    scenarios.append(("Travaux niveau haut",
                      analyser(replace(bien, travaux=travaux_haut, apport=apport_central), h)))
    return [ResultatStress(nom, a.meilleur.cf_apres_impot_mensuel) for nom, a in scenarios]
