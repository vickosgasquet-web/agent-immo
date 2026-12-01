import pytest

from agent.marche import dvf

BASE = {k: "" for k in ["id_mutation", "date_mutation", "nature_mutation", "valeur_fonciere", "id_parcelle",
                        "lot1_numero", "type_local", "surface_reelle_bati", "nombre_pieces_principales",
                        "latitude", "longitude", "adresse_nom_voie"]}


def ligne(**kw):
    d = dict(BASE, id_mutation="M1", date_mutation="2024-05-01", nature_mutation="Vente", valeur_fonciere="100000",
             id_parcelle="34032000AB0001", lot1_numero="12", type_local="Appartement", surface_reelle_bati="50",
             nombre_pieces_principales="2", latitude="43.34", longitude="3.21", adresse_nom_voie="RUE X")
    d.update(kw)
    return d


def test_vente_simple():
    v = dvf.filtrer([ligne()])
    assert len(v) == 1 and v[0].prix_m2 == 2000 and v[0].typologie == "T2" and v[0].section == "AB"


def test_dependance_toleree_et_doublon_de_ligne():
    rows = [ligne(), ligne(type_local="Dépendance", surface_reelle_bati=""), ligne()]
    assert len(dvf.filtrer(rows)) == 1


def test_exclusions():
    assert dvf.filtrer([ligne(nature_mutation="Vente en l'état futur d'achèvement")]) == []
    assert dvf.filtrer([ligne(), ligne(lot1_numero="13")]) == []          # 2 appartements
    assert dvf.filtrer([ligne(), ligne(type_local="Maison")]) == []
    assert dvf.filtrer([ligne(valeur_fonciere="1")]) == []                # prix symbolique
    assert dvf.filtrer([ligne(surface_reelle_bati="5")]) == []
    assert dvf.filtrer([ligne(nombre_pieces_principales="0")]) == []


def test_stats_et_evolution():
    vs = [dvf.Vente("2024-01-01", p, 50, 2, None, None, "AB", "") for p in (50_000, 75_000, 100_000)]
    s = dvf.stats(vs)
    assert s.n == 3 and s.mediane_m2 == 1500
    assert dvf.evolution(1000, 1100) == pytest.approx(0.10)
    assert dvf.stats([]).mediane_m2 is None


def test_autour():
    proche = dvf.Vente("2024-01-01", 100_000, 50, 2, 43.3400, 3.2100, "AB", "")
    loin = dvf.Vente("2024-01-01", 100_000, 50, 2, 43.3600, 3.2100, "AB", "")   # ~2,2 km
    assert dvf.autour([proche, loin], 43.341, 3.21, 500) == [proche]
    assert dvf.distance_m(43.34, 3.21, 43.36, 3.21) == pytest.approx(2224, rel=0.01)
