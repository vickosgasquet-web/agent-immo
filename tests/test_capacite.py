import pytest

from agent.calculs import capacite
from agent.config import Hypotheses, charger

H = Hypotheses()


def test_capacite_sans_loyer_taux_zero():
    h = H.avec(taux_credit=0.0, taux_assurance=0.0)
    # 1 950 × 35 % = 682,50 €/mois × 300 mois = 204 750 €
    assert capacite.capacite_emprunt(h) == pytest.approx(204_750)


def test_capacite_avec_loyer_pondere():
    h = H.avec(taux_credit=0.0, taux_assurance=0.0)
    # (1 950 + 70 % × 500) × 35 % = 805 €/mois × 300 = 241 500 €
    assert capacite.capacite_emprunt(h, loyer_nouveau=500) == pytest.approx(241_500)


def test_capacite_profil_reel():
    # 682,50 / 0,0054733 ≈ 124 700 €
    assert capacite.capacite_emprunt(H) == pytest.approx(124_696, abs=5)


def test_endettement_apres_achat():
    h2 = capacite.apres_achat(H, mensualite=500, loyer=500)
    assert capacite.taux_endettement(h2) == pytest.approx(500 / 2300)


def test_config_yaml_coherente_avec_defauts():
    assert charger() == H
