import json

from agent.dashboard import exporter_tableur, section


def _a(id_, classement, badges=(), note=50, pmax=90000, prix=100000):
    return {"id": id_, "classement": classement, "badges": list(badges), "note": note, "ville": "Béziers",
            "pieces": 2, "surface": 40, "prix": prix, "pmax": pmax, "cf": -10, "loue": False,
            "raison": "r", "nouvelle": False}


def test_section_reprend_le_regroupement_du_tableau_de_bord():
    assert section(_a("x", "Poubelle", ["opportunité"]), set()) == "Opportunités à creuser"
    assert section(_a("x", "Poubelle"), {"x"}) == "Opportunités à creuser"
    assert section(_a("x", "Non analysée"), {"x"}) == "Non analysée"
    assert section(_a("x", "À surveiller"), set()) == "À surveiller"


def test_export_trie_et_calcule_la_remise(tmp_path):
    (tmp_path / "dashboard").mkdir()
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "favoris.txt").write_text("b\n", encoding="utf-8")
    out = exporter_tableur([_a("a", "Poubelle", note=80), _a("b", "Poubelle"), _a("c", "À surveiller", note=40)], tmp_path)
    d = json.loads(out.read_text(encoding="utf-8"))
    assert [l["id"] for l in d["annonces"]] == ["c", "b", "a"]
    assert d["annonces"][1]["favori"] is True
    assert d["annonces"][0]["remise"] == 0.1


def test_tsv_ne_garde_que_les_biens_a_regarder(tmp_path):
    from agent.dashboard import COLONNES_SHEET
    (tmp_path / "dashboard").mkdir()
    a = _a("a", "À surveiller")
    a["rdt"] = 0.1234
    a["raison"] = "ligne\tavec\ntabulation"
    exporter_tableur([a, _a("b", "Poubelle")], tmp_path)
    lignes = (tmp_path / "dashboard" / "tableur.tsv").read_text(encoding="utf-8").splitlines()
    assert len(lignes) == 1
    cel = lignes[0].split("\t")
    assert len(cel) == len(COLONNES_SHEET)
    assert cel[0] == "À surveiller" and cel[13] == "0,1234" and cel[18] == "ligne avec tabulation"
