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
