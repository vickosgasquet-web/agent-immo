"""Rentabilité de biens « types » d'une ville (prix médian DVF × loyer hypothèse) via les scripts de calcul.

Sert à répondre à : l'autofinancement est-il possible dans cette ville, et à quel prix ?
"""
from __future__ import annotations

from agent.calculs.capacite import capacite_emprunt
from agent.calculs.cashflow import Bien, analyser, prix_max_cashflow_nul
from agent.config import Hypotheses


def loyer_retenu(bas: float, central: float, position: float = 0.5) -> float:
    return bas + (central - bas) * position


def evaluer(marche: dict, h: Hypotheses) -> list[dict]:
    loyers = marche["loyers"]["hypothese_meuble_hc_eur_m2"]
    defauts = marche["charges_par_defaut"]
    res = []
    for bt in marche["biens_types"]:
        l = loyers[bt["typo"]]
        loyer = round(loyer_retenu(l["bas"], l["central"]) * bt["surface"])
        b = Bien(prix=bt["prix"], surface=bt["surface"], loyer_mensuel=loyer,
                 charges_copro_annuelles=defauts["copro_eur_m2_an"] * bt["surface"],
                 taxe_fonciere_annuelle=defauts["taxe_fonciere_mois_loyer"] * loyer,
                 mobilier=h.mobilier_par_typo.get(bt["typo"], 6000), vacance_mois=bt.get("vacance", 1))
        a = analyser(b, h)
        pmax = prix_max_cashflow_nul(b, h)
        res.append({"nom": bt["nom"], "prix": bt["prix"], "surface": bt["surface"], "loyer": loyer,
                    "rendement_brut": a.rendement_brut, "cf": a.meilleur.cf_apres_impot_mensuel,
                    "regime": a.meilleur.nom, "prix_max_cf0": pmax,
                    "emprunt": a.financement.emprunt, "dans_capacite": a.financement.emprunt <= capacite_emprunt(h, loyer),
                    "decote_necessaire": None if pmax is None else pmax / bt["prix"] - 1})
    return res
