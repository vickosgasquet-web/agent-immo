"""Lecture du loyer d'un bail en cours dans le texte de l'annonce (montants à la française)."""
import pytest

from agent.analyse import _montant_euros, bail_en_cours


@pytest.mark.parametrize("texte, attendu", [
    ("locataire en place, loyer 401,83 € hors charges par mois", 401.83),
    ("loyer mensuel 534,18 € HC (6 410,16 €/an)", 534.18),
    ("loué 488 € + 62 € de charges", 488.0),
    ("loyer minimum 6 208,53 € TTC/an", 6208.53),
    ("loyer 1\u202f050 € HC", 1050.0),
    ("loyer 1.050 € HC", 1050.0),
    ("bail du 07/07/2017, loyer hors charges 698,33 €", 698.33),
    ("loyer 470 euros", 470.0),
    ("bail en cours, loyer non communiqué", None),
])
def test_montant_euros(texte, attendu):
    assert _montant_euros(texte) == attendu


def test_bail_en_cours_lit_les_centimes():
    f = {"occupe": True, "bail_connu": "locataire en place, loyer 401,83 € hors charges par mois",
         "surface": 36, "charges_copro_annuelles": 548}
    assert bail_en_cours(f)["loyer"] == pytest.approx(401.83)


@pytest.mark.parametrize("texte, attendu", [
    ("loyer minimum 6 208,53 € TTC/an + loyers complémentaires", 6208.53 / 12),
    ("loyer 4 800 € par an", 400.0),
    ("loyer 4 800 € annuel", 400.0),
    ("loyer mensuel 534,18 € HC (6 410,16 €/an)", 534.18),
])
def test_montant_annuel_ramene_au_mois(texte, attendu):
    assert _montant_euros(texte, mensuel=True) == pytest.approx(attendu)
