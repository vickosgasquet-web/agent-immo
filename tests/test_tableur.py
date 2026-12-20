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


def test_sheet_ne_garde_que_les_biens_a_regarder(tmp_path):
    from agent.dashboard import COLONNES_SHEET
    (tmp_path / "dashboard").mkdir()
    a = _a("a", "À surveiller")
    a["rdt"] = 0.12345
    a["raison"] = "ligne\tavec\nretour"
    exporter_tableur([a, _a("b", "Poubelle")], tmp_path)
    rows = json.loads((tmp_path / "dashboard" / "sheet.json").read_text(encoding="utf-8"))
    assert len(rows) == 1 and len(rows[0]) == len(COLONNES_SHEET)
    assert rows[0][0] == "À surveiller" and rows[0][13] == 0.1235 and rows[0][18] == "ligne avec retour"


def test_page_sans_revenu_de_l_utilisateur():
    from agent.config import charger
    from agent.dashboard import hypotheses_page
    h = hypotheses_page(charger())
    assert "revenu_net_mensuel" not in h and "credits_en_cours_mensuels" not in h
    assert h["taux_credit"] > 0 and "apport_max_par_bien" in h


def test_section_masquee_prioritaire():
    assert section(_a("x", "À visiter"), {"x"}, {"x"}) == "Masquées"
    assert section(_a("y", "À visiter"), set(), {"x"}) == "À visiter"
