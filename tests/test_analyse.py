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


def test_loyer_degressif_et_surface_incoherente():
    petit = analyser_annonce(annonce(pieces=1, surface=25, prix=40_000), H)
    grand = analyser_annonce(annonce(pieces=1, surface=54, prix=40_000), H)
    # 54 m² en 1 pièce : 30 m² plein tarif + 24 m² à moitié → loyer < 54/25 × loyer du 25 m²
    assert grand["loyer"]["retenu"] < petit["loyer"]["retenu"] * 54 / 25 * 0.8
    assert any("incohérente" in d for d in grand["note"].drapeaux_rouges)
    assert grand["note"].classement != "À visiter"
    t5 = analyser_annonce(annonce(pieces=5, surface=100, prix=80_000), H)
    assert "T3 × 0,9" in t5["loyer"]["source"]


def test_a_negocier_et_badges():
    from agent.analyse import SEUIL_NEGOCIATION
    base_r = analyser_annonce(annonce(prix=60_000), H)
    pmax = base_r["prix_max_cf0"]
    # prix affiché juste au-dessus du prix max : à négocier, pas poubelle
    r = analyser_annonce(annonce(prix=round(pmax / 0.95)), H)
    assert r["a_negocier"] and r["note"].classement == "À surveiller" and "À négocier" in r["note"].raison
    assert "à négocier" in r["badges"]
    # trop loin du prix max : poubelle
    r2 = analyser_annonce(annonce(prix=round(pmax / (SEUIL_NEGOCIATION - 0.1))), H)
    assert r2["note"].classement == "Poubelle"
    # très sous la médiane DVF, centre, DPE D, rien à signaler → opportunité
    r3 = analyser_annonce(annonce(prix=40_000), H)
    assert "opportunité" in r3["badges"]


def test_bien_loue_utilise_le_loyer_du_bail():
    r = analyser_annonce(annonce(pieces=1, surface=37, prix=59_000, occupe=True, bail_connu="loyer 430 € HC"), H)
    assert r["loyer"]["retenu"] == 430 and r["loyer"]["bail"]
    assert not r["bien"].meuble and r["bien"].mobilier == 0
    assert set(r["analyse"].regimes) == {"micro_foncier", "foncier_reel"}
    assert any("Vendu loué" in x for x in r["note"].alertes)
    rm = analyser_annonce(annonce(pieces=1, surface=37, prix=59_000, occupe=True, bail_connu="bail meublé, 480 euros"), H)
    assert rm["loyer"]["retenu"] == 480 and rm["bien"].meuble


def test_bail_charges_comprises_converti_en_hc():
    r = analyser_annonce(annonce(pieces=3, surface=48, prix=50_000, occupe=True, charges_copro_annuelles=600,
                                 bail_connu="loué 550 € charges comprises"), H)
    assert r["loyer"]["retenu"] == 550 - 600 * 0.4 / 12


def test_loyer_bail_tres_eleve_signale():
    r = analyser_annonce(annonce(pieces=2, surface=35, prix=60_000, occupe=True, bail_connu="loué 900 € HC"), H)
    assert "loyer à vérifier" in r["badges"] and any("130 %" in x for x in r["note"].alertes)


def test_a_renover_travaux_par_defaut_eleves():
    r = analyser_annonce(annonce(prix=40_000, description="T2 à rénover, plateau"), H)
    assert r["travaux"]["probable"] == 400 * 45 and r["travaux"]["confiance"] == "faible"


def test_vendu_loue_sans_loyer_elimine():
    r = analyser_annonce(annonce(occupe=True, bail_connu="vendu loué (loyer non indiqué)"), H)
    assert r["note"].classement == "Poubelle" and "bail" in r["note"].raison


def test_qpv_detecte_par_nom_de_quartier():
    r = analyser_annonce(annonce(ville="Nîmes", code_insee="30189", quartier="Pissevin", lat=None, lon=None), H)
    assert r["note"].details["Pénalités"] == -5 and any("QPV" in x for x in r["note"].alertes)


def test_projet_renovation_et_alerte_qpv_centre():
    r = analyser_annonce(annonce(prix=40_000, description="Projet de rénovation"), H)
    assert r["travaux"]["probable"] == 400 * 45
    assert any("QPV « Centre Ville »" in x for x in r["note"].alertes)  # Béziers, coordonnées du centre


def test_sous_offre_et_residence_services_eliminees():
    assert "sous offre" in analyser_annonce(annonce(description="Bel appartement ***SOUS OFFRE D'ACHAT***"), H)["note"].raison.lower()
    r = analyser_annonce(annonce(description="Investissement par bail commercial en résidence étudiante"), H)
    assert "bail commercial" in r["note"].raison
