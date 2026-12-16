from agent.veille import orpi

PAGE = ("<html><body><h1>Appartement à vendre 3 pièces • 62,5 m 2 • Béziers • 72 000 €</h1>"
        "<p>Copropriété de 12 lots Charges annuelles : 900 €</p><p>Bien d'investissement À rafraîchir Prix revisité</p>"
        "<p>Étage 2</p><h2>L'avis de l'agent</h2><p>T3 vendu loué, loyer 520 € hors charges, immeuble sans ascenseur. "
        "Classe énergie D.</p><p>Les informations sur les risques</p></body></html>")


def test_extraire():
    e = orpi.extraire(PAGE, "https://www.orpi.com/x/")
    assert (e["pieces"], e["surface"], e["prix"], e["ville"]) == (3, 62.5, 72000, "Béziers")
    assert e["charges_copro_annuelles"] == 900 and e["nb_lots"] == 12 and e["etage"] == 2
    assert e["dpe"] == "D" and e["ascenseur"] is False and e["etat"] == "À rafraîchir" and e["prix_revise"]
    assert e["occupe"] and "520" in e["bail_connu"]
    y = orpi.annonce_yaml(e, "34032", "beziers-20261216-orpi-01")
    assert y["faits"]["code_insee"] == "34032" and y["source"]["site"].startswith("orpi")
