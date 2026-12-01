import pytest

from agent.config import Hypotheses
from agent.marche import biens_types, dvf, synthese


def test_loyer_retenu():
    assert biens_types.loyer_retenu(10, 12) == pytest.approx(11)
    assert biens_types.loyer_retenu(10, 12, 0) == pytest.approx(10)


def test_synthese_minimale():
    vs = [dvf.Vente(f"{a}-06-01", p, 50, 2, 43.34, 3.215, "AB", "") for a in (2021, 2022, 2023, 2024, 2025)
          for p in (50_000, 60_000)]
    s = synthese.synthese("34032", vs, centre=(43.34, 3.215))
    assert s["par_annee"][2025]["mediane_eur_m2"] == 1100
    assert s["evolution_mediane"]["1_an"] == 0.0
    assert s["par_distance_au_centre_2024_2025"]["zones"]["hypercentre (< 600 m)"]["tous"]["n"] == 4


def test_biens_types_cohérent_avec_analyse():
    marche = {"loyers": {"hypothese_meuble_hc_eur_m2": {"T2": {"bas": 10, "central": 12, "haut": 14}}},
              "charges_par_defaut": {"copro_eur_m2_an": 30, "taxe_fonciere_mois_loyer": 1.5},
              "biens_types": [{"nom": "x", "typo": "T2", "surface": 40, "prix": 60_000}]}
    r = biens_types.evaluer(marche, Hypotheses(mobilier_par_typo={"T2": 6000}))[0]
    assert r["loyer"] == 440 and r["rendement_brut"] == pytest.approx(440 * 12 / 60_000)
    assert r["prix_max_cf0"] < 60_000 and r["cf"] < 0
