import pytest

from agent.calculs import fiscalite


def test_micro_bic():
    # 10 000 € de recettes, abattement 50 %, TMI 11 % + PS 18,6 % → 5 000 × 0,296 = 1 480 €
    assert fiscalite.impot_micro(10_000, 0.5, 0.11, 0.186) == pytest.approx(1480.0)


def test_micro_foncier():
    # 10 000 € × 70 % × (11 % + 17,2 %) = 1 974 €
    assert fiscalite.impot_micro(10_000, 0.3, 0.11, 0.172) == pytest.approx(1974.0)


def test_reel_amortissement_partiel():
    # résultat avant amort = 10000 - 3000 - 2000 = 5000 ; amort 4000 → imposable 1000 → 296 €
    r = fiscalite.impot_lmnp_reel(10_000, 3_000, [2_000], [4_000], 0.11, 0.186)
    assert r.annee1 == pytest.approx(296.0)


def test_reel_amortissement_ne_cree_pas_de_deficit_et_se_reporte():
    # An 1 : résultat 5000, amort 6000 → impôt 0, 1000 reportés
    # An 2 : résultat 5000, amort 3000 + 1000 reporté → imposable 1000 → 296 €
    r = fiscalite.impot_lmnp_reel(10_000, 3_000, [2_000, 2_000], [6_000, 3_000], 0.11, 0.186)
    assert r.impots_par_annee == pytest.approx([0.0, 296.0])


def test_reel_deficit_hors_amortissement_reporte():
    # An 1 : 10000 - 3000 - 9000 = -2000 (déficit reporté) ; an 2 : 5000 - 2000 = 3000, amort 0 → 888 €
    r = fiscalite.impot_lmnp_reel(10_000, 3_000, [9_000, 2_000], [0, 0], 0.11, 0.186)
    assert r.impots_par_annee == pytest.approx([0.0, 888.0])


def test_foncier_reel():
    r = fiscalite.impot_foncier_reel(10_000, 3_000, [2_000], 0.11, 0.172)
    assert r.annee1 == pytest.approx(5_000 * 0.282)
