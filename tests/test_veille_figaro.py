from agent.veille import figaro

PAGE = ("<html><head><title>x</title></head><body><h1>Vente appartement 3 pièces 62,5 m² à Beziers (34500), 71 000 € : Figaro</h1>"
        "<p>Taxe foncière 820 €</p><p>Bilan énergie du bien D Voir le bilan</p>"
        "<p>Les atouts du bien Balcon Caractéristiques 62m² de surface 3 pièces Voir tout</p>"
        "<p>Description T3 au deuxième étage sans ascenseur, vendu loué, loyer 540 € hors charges. … Voir la suite</p></body></html>")


def test_extraire_et_coordonnees():
    e = figaro.extraire(PAGE, "u", {"lat": 43.34151, "lon": 3.21502})
    assert (e["pieces"], e["surface"], e["prix"], e["ville"]) == (3, 62.5, 71000, "Béziers")
    assert e["taxe_fonciere"] == 820 and e["dpe"] == "D" and e["etage"] == 2 and e["ascenseur"] is False
    assert e["exterieur"] == "Balcon" and e["occupe"] and "540" in e["bail_connu"]
    assert figaro._precis(43.35) is None and figaro._precis(43.35936) == 43.35936


def test_importer_ne_reutilise_pas_un_numero(tmp_path, monkeypatch):
    """Régression du 2026-12-17 : numéroter au nombre de fichiers écrasait des annonces après une fusion."""
    from datetime import date
    jour = date.today().strftime("%Y%m%d")
    d = tmp_path / "data" / "annonces"
    d.mkdir(parents=True)
    for n in (1, 3):
        (d / f"beziers-{jour}-figaro-{n:02d}.yaml").write_text(f"source: {{url: u{n}}}\n", encoding="utf-8")
    monkeypatch.setattr(figaro, "liste", lambda *a, **k: {"https://x/annonce-1.html": {}})
    monkeypatch.setattr(figaro, "_get", lambda url: PAGE)
    monkeypatch.setattr(figaro.time, "sleep", lambda s: None)
    assert figaro.importer(tmp_path) == [f"beziers-{jour}-figaro-04"]
    assert (d / f"beziers-{jour}-figaro-03.yaml").read_text(encoding="utf-8") == "source: {url: u3}\n"
