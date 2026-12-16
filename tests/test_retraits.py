import pytest

from agent.retraits import ids_jinka, jinka_de

U = "https://www.jinka.fr/ad/003d3602-3aeb-4f99-a70f-13df654d8cb4"


def test_ids_et_extraction():
    assert ids_jinka(U + "\nnimporte quoi\n003d3602-3aeb-4f99-a70f-13df654d8cb5") == {
        "003d3602-3aeb-4f99-a70f-13df654d8cb4", "003d3602-3aeb-4f99-a70f-13df654d8cb5"}
    assert jinka_de({"source": {"url": "https://x.fr/a", "autres_urls": [U]}}) == "003d3602-3aeb-4f99-a70f-13df654d8cb4"


def test_garde_fou_liste_partielle(tmp_path):
    from agent.retraits import marquer
    (tmp_path / "data" / "annonces").mkdir(parents=True)
    (tmp_path / "data" / "annonces" / "a.yaml").write_text(f"id: a\nsource:\n  url: {U}\nfaits: {{}}\n")
    (tmp_path / "data" / "annonces.json").write_text('{"annonces": {}}')
    with pytest.raises(ValueError):
        marquer(set(), tmp_path)
