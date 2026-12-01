import pytest

from agent import notation as n


def test_interpolation_cashflow():
    assert n.score_cashflow(-80) == 0
    assert n.score_cashflow(0) == 12
    assert n.score_cashflow(25) == pytest.approx(14.5)
    assert n.score_cashflow(500) == 25


def test_stress():
    assert n.score_stress([10, -10, -60, 0]) == pytest.approx(2.5 + 1 + 0 + 2.5)


def test_prix_dvf():
    assert n.score_prix_dvf(-0.20) == 15
    assert n.score_prix_dvf(0) == 6
    assert n.score_prix_dvf(0.05) == pytest.approx(3)
    assert n.score_prix_dvf(-0.075) == pytest.approx(10.5)
    assert n.score_prix_dvf(None) == 0


def test_dpe_travaux():
    assert n.score_dpe_travaux("D", 2_000, 60_000, "moyen") == 5 + 4
    assert n.score_dpe_travaux("F", 9_000, 60_000, "élevé") == 1 + 1
    assert n.score_dpe_travaux(None, 0, 60_000, "faible") == 0


def test_copro_plafonnee_sans_pv():
    assert n.score_copro(15, False, 1, pv_ag=True) == 5
    assert n.score_copro(15, False, 1, pv_ag=False) == 2
    assert n.score_copro(None, None, None, pv_ag=False) == 0


def test_liquidite_et_penalite():
    assert n.score_liquidite(2, 4, False, 1) == 3
    assert n.score_liquidite(1, 0, None, 2) == 4
    assert n.penalite(["qpv", "ppri_bleu", "nuisance", "submersion"]) == -15


def base(total, **kw):
    d = dict(details={}, total=total, eliminatoire=None, infos_manquantes=[], drapeaux_rouges=[])
    d.update(kw)
    return n.Note(**d)


def test_classement():
    assert n.classer(base(75)).classement == n.A_VISITER
    assert n.classer(base(75, infos_manquantes=["DPE"])).classement == n.A_SURVEILLER
    assert n.classer(base(60)).classement == n.A_SURVEILLER
    assert n.classer(base(50)).classement == n.POUBELLE
    r = n.classer(base(90, eliminatoire="Cash-flow −120 €/mois < −50."))
    assert r.classement == n.POUBELLE and "−120" in r.raison
