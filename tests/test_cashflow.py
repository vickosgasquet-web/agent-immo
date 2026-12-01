"""Cas chiffrés vérifiés à la main (taux 0 pour des calculs simples)."""
from dataclasses import replace

import pytest

from agent.calculs.cashflow import (LMNP_REEL, MICRO_BIC, MICRO_FONCIER, Bien, analyser, financement,
                                    prix_max_cashflow_nul)
from agent.calculs.stress import executer_stress
from agent.config import Hypotheses

H = Hypotheses()  # valeurs par défaut identiques aux YAML validés


def test_financement_garantie_financee():
    # notaire 8 000 ; hors garantie = 100 000 + 8 000 + 1 000 = 109 000 ; apport = min(8 000, 20 000)
    # emprunt = 101 000 / 0,988 = 102 226,72 ; garantie = 1 226,72
    f = financement(Bien(prix=100_000, loyer_mensuel=0, charges_copro_annuelles=0, taxe_fonciere_annuelle=0), H)
    assert f.frais_notaire == pytest.approx(8_000)
    assert f.apport == pytest.approx(8_000)
    assert f.emprunt == pytest.approx(102_226.72, abs=0.01)
    assert f.garantie == pytest.approx(1_226.72, abs=0.01)
    assert f.cout_total - f.apport == pytest.approx(f.emprunt)


def test_apport_plafonne():
    b = Bien(prix=200_000, loyer_mensuel=0, charges_copro_annuelles=0, taxe_fonciere_annuelle=0,
             travaux=10_000, mobilier=6_000)
    assert financement(b, H).apport == pytest.approx(20_000)


# Cas « à la main » : taux 0, assurance 0, garantie 0 → emprunt 100 000 sur 300 mois = 333,33 €/mois
H0 = H.avec(taux_credit=0.0, taux_assurance=0.0, garantie_pct=0.0)
B0 = Bien(prix=100_000, loyer_mensuel=800, charges_copro_annuelles=1_000, taxe_fonciere_annuelle=600,
          vacance_mois=1, apport=9_000)


def test_cas_main_micro_bic():
    a = analyser(B0, H0)
    assert a.financement.emprunt == pytest.approx(100_000)
    assert a.financement.mensualite_totale == pytest.approx(333.333, abs=0.001)
    assert a.loyers_encaisses == pytest.approx(8_800)
    r = a.regimes[MICRO_BIC]
    # charges : copro NR 600 + récup. vacance 400/12 + TF 600 + PNO 144 + entretien 440 + CFE 300 = 2 117,33
    assert r.total_charges == pytest.approx(2_117.333, abs=0.001)
    # CF avant impôt = (8 800 - 2 117,33 - 4 000) / 12 = 223,56
    assert r.cf_avant_impot_mensuel == pytest.approx(223.556, abs=0.001)
    # recettes micro = 8 800 + 400 × 11/12 = 9 166,67 ; impôt = 9 166,67 × 50 % × 29,6 % = 1 356,67
    assert r.impot_moyen == pytest.approx(1_356.667, abs=0.001)
    assert r.cf_apres_impot_mensuel == pytest.approx(223.556 - 113.056, abs=0.001)
    assert a.rendement_brut == pytest.approx(0.096)


def test_cas_main_lmnp_reel():
    r = analyser(B0, H0).regimes[LMNP_REEL]
    # + comptable 400 → CF avant impôt = (8 800 - 2 517,33 - 4 000)/12 = 190,22
    assert r.cf_avant_impot_mensuel == pytest.approx(190.222, abs=0.001)
    # déductible = 1000 + 600 + 144 + 440 + 300 + 400 = 2 884 ; résultat = 9 166,67 - 2 884 = 6 282,67
    # amort bâti = (100 000 + 8 000 + 1 000) × 85 % / 30 = 3 088,33 → imposable 3 194,33 × 29,6 % = 945,52
    assert r.impot_annee1 == pytest.approx(945.523, abs=0.001)
    assert r.impot_moyen == pytest.approx(945.523, abs=0.001)


def test_meilleur_regime():
    a = analyser(B0, H0)
    assert a.meilleur.nom == LMNP_REEL  # 111,43 > 110,50


def test_gestion_agence_10pc():
    a = analyser(B0, H0)
    b = analyser(B0, H0.avec(gestion_agence=True))
    diff = a.regimes[MICRO_BIC].cf_avant_impot_mensuel - b.regimes[MICRO_BIC].cf_avant_impot_mensuel
    assert diff == pytest.approx(880 / 12)  # 10 % de 8 800


def test_location_nue():
    a = analyser(replace(B0, meuble=False), H0)
    assert set(a.regimes) == {MICRO_FONCIER, "foncier_reel"}
    assert "cfe" not in a.regimes[MICRO_FONCIER].charges_annuelles


def test_plafond_micro_bic():
    a = analyser(replace(B0, loyer_mensuel=8_000), H0)
    assert MICRO_BIC not in a.regimes


def test_stress_degrade_le_cashflow():
    b = replace(B0, travaux=5_000, travaux_haut=15_000, apport=None)
    central = analyser(b, H).meilleur.cf_apres_impot_mensuel
    res = executer_stress(b, H)
    assert len(res) == 4
    assert all(r.cf_apres_impot_mensuel < central for r in res)


def test_stress_travaux_haut_emprunte_meme_si_apport_disponible():
    # apport central = 8 000 + 5 000 = 13 000 < 20 000 : le surcoût doit quand même dégrader le cash-flow
    b = replace(B0, travaux=5_000, travaux_haut=15_000, apport=None)
    central = analyser(b, H).meilleur.cf_apres_impot_mensuel
    travaux = [r for r in executer_stress(b, H) if r.nom.startswith("Travaux")][0]
    assert travaux.cf_apres_impot_mensuel < central - 30


def test_prix_max_cashflow_nul():
    b = replace(B0, prix=150_000, apport=None)
    pmax = prix_max_cashflow_nul(b, H)
    assert pmax is not None and pmax < 150_000
    assert analyser(replace(b, prix=pmax), H).meilleur.cf_apres_impot_mensuel >= 0
    assert analyser(replace(b, prix=pmax + 50), H).meilleur.cf_apres_impot_mensuel < 0


def test_prix_max_none_si_loyer_trop_faible():
    b = replace(B0, loyer_mensuel=100, charges_copro_annuelles=3_000, apport=None)
    assert prix_max_cashflow_nul(b, H) is None
