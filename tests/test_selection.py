from agent.selection import ecrire, nettoyer


def test_nettoyer_filtre_et_trie():
    e = nettoyer({"fav": ["b-2", "a-1", "a-1", "<script>", ""], "masq": None, "autre": ["x"]})
    assert e == {"fav": ["a-1", "b-2"], "masq": []}


def test_ecrire(tmp_path):
    (tmp_path / "data").mkdir()
    ecrire({"fav": ["a-1"], "masq": ["b-2", "c-3"]}, tmp_path)
    assert (tmp_path / "data" / "favoris.txt").read_text() == "a-1\n"
    assert (tmp_path / "data" / "masquees.txt").read_text().split() == ["b-2", "c-3"]
