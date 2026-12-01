from agent.marche import collecte

PAGE = """
<table><caption>POP T2 - Population en historique depuis 1968</caption>
<tr><th>Population et densité</th><th>2012</th><th>2023</th></tr>
<tr><td>Population</td><td>72 970</td><td>81 545</td></tr></table>
<table><caption>LOG T2 - Part des logements</caption>
<tr><th>Catégorie</th><th>2012</th><th>2023</th></tr>
<tr><td>Logements vacants</td><td>17,4</td><td>15,6</td></tr></table>
<table><caption>REV T1 - Niveau de vie médian et taux de pauvreté en 2023</caption>
<tr><th>Niveau de vie médian et taux de pauvreté</th><th>2023</th></tr>
<tr><td>Niveau de vie médian (en euros)</td><td>18 390</td></tr>
<tr><td>Taux de pauvreté à 60 % de la médiane (en %)</td><td>38,8</td></tr></table>
"""


def test_indicateurs_insee():
    i = collecte.indicateurs_insee(PAGE)
    assert i["population"] == {"2012": 72970, "2023": 81545}
    assert i["logements_vacants_pct"] == {"2012": 17.4, "2023": 15.6}
    assert i["niveau_vie_median_eur"] == 18390 and i["taux_pauvrete_pct"] == 38.8
