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
