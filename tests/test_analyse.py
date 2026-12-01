"""Annonces FICTIVES (tests uniquement) passées dans toute la chaîne d'analyse."""
import copy

import yaml

from agent import historique
from agent.analyse import analyser_annonce
from agent.config import RACINE, charger
from agent.fiche_bien import fiche

H = charger()
BASE = yaml.safe_load((RACINE / "data/annonces/MODELE.yaml").read_text(encoding="utf-8"))


def annonce(**faits):
    a = copy.deepcopy(BASE)
    a["faits"].update(dict(prix=42_000, surface=45, pieces=2, lat=43.3415, lon=3.2150, dpe="D",
                           charges_copro_annuelles=600, taxe_fonciere=500, etage=1), **faits)
    return a


def test_chaine_complete_et_fiche():
    r = analyser_annonce(annonce(), H)
    assert r["reference_dvf"]["base"].startswith("T2 à moins de")
    assert 0 <= r["note"].total <= 100
    md = fiche(r, H, 35_000, 10_000)
    for titre in ("## Note détaillée", "## Hypothèses", "## Questions", "## Checklist de visite", "## Prix d'offre"):
        assert titre in md


def test_infos_manquantes_interdisent_a_visiter():
    r = analyser_annonce(annonce(dpe=None, taxe_fonciere=None), H)
    assert {"DPE", "taxe foncière"} <= set(r["note"].infos_manquantes)
    assert r["note"].classement != "À visiter"


def test_viager_et_cashflow_eliminatoires():
    assert analyser_annonce(annonce(type_vente="viager"), H)["note"].classement == "Poubelle"
    r = analyser_annonce(annonce(prix=90_000), H)
    assert r["note"].classement == "Poubelle" and "Cash-flow" in r["note"].raison


def test_montpellier_patrimonial_non_elimine_sur_cashflow():
    a = annonce(ville="Montpellier", code_insee="34172", prix=85_000, surface=23, pieces=1, lat=None, lon=None)
    r = analyser_annonce(a, H)
    assert "Cash-flow" not in (r["note"].eliminatoire or "")
    assert any("patrimoniale" in x for x in r["note"].alertes)


def test_dpe_g_sans_travaux_chiffres_elimine():
    assert "DPE G" in analyser_annonce(annonce(dpe="G"), H)["note"].raison


def test_historique_baisse_et_doublon():
    h = {"annonces": {}}
    f = annonce()["faits"]
    historique.enregistrer(h, "a", f, "u1", jour="2026-12-01")
    f2 = dict(f, prix=40_000)
    e = historique.enregistrer(h, "a", f2, "u2", jour="2026-12-08")
    assert e["statut"] == historique.BAISSE and e["urls"] == ["u1", "u2"]
    e2 = historique.enregistrer(h, "b", dict(f, surface=45.6), "u3", jour="2026-12-08")
    assert e2["doublons_possibles"] == ["a"]


def test_commune_sans_fiche_marche_ecartee_sans_inventer():
    import pytest
    from agent.analyse import SansFicheMarche
    with pytest.raises(SansFicheMarche):
        analyser_annonce(annonce(ville="Sète", code_insee="34301"), H)
