import pytest

from agent.calculs import credit


def test_mensualite_reference_200k_3pc_20ans():
    # Valeur publiée par tous les simulateurs : 200 000 € à 3 % sur 20 ans = 1 109,20 €/mois
    assert credit.mensualite_hors_assurance(200_000, 0.03, 240) == pytest.approx(1109.20, abs=0.01)


def test_mensualite_taux_zero():
    assert credit.mensualite_hors_assurance(120_000, 0.0, 240) == pytest.approx(500.0)


def test_mensualite_profil_100k_3_9pc_25ans():
    # Calcul à la main : r = 0,00325 ; (1+r)^300 = 2,6468 ; 100000*r/(1-1/2,6468) = 522,33
    m = credit.mensualite_hors_assurance(100_000, 0.039, 300)
    assert m == pytest.approx(522.33, abs=0.05)
    # assurance 0,30 %/an sur le capital initial = 25 €/mois
    assert credit.assurance_mensuelle(100_000, 0.003) == pytest.approx(25.0)
    assert credit.mensualite_totale(100_000, 0.039, 300, 0.003) == pytest.approx(547.33, abs=0.05)


def test_capital_nul():
    assert credit.mensualite_hors_assurance(0, 0.04, 300) == 0.0


def test_tableau_annuel_coherent():
    t = credit.tableau_annuel(100_000, 0.039, 300)
    assert len(t) == 25
    assert sum(l.capital_rembourse for l in t) == pytest.approx(100_000, abs=0.01)
    assert t[-1].capital_restant == pytest.approx(0, abs=0.01)
    # intérêts totaux = 300 mensualités - capital
    total = credit.mensualite_hors_assurance(100_000, 0.039, 300) * 300 - 100_000
    assert sum(l.interets for l in t) == pytest.approx(total, abs=0.01)
    # premier mois : 100000 × 0,325 % = 325 € d'intérêts → année 1 un peu moins de 12 × 325
    assert 3800 < t[0].interets < 3900
    assert t[0].interets > t[1].interets
