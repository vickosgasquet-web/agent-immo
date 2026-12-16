import json

import yaml

from agent.doublons import fusionner, meme_bien


def a(prix, surface=40, pieces=2, url="u", **f):
    return {"id": "x", "source": {"url": url, "date_vue": "2026-12-16"},
            "faits": dict(code_insee="34032", pieces=pieces, surface=surface, prix=prix, **f)}


def test_meme_bien():
    assert meme_bien(a(60000), a(61500, surface=40.8))
    assert not meme_bien(a(60000), a(63000)) and not meme_bien(a(60000), a(60000, pieces=3))


def test_fusion_garde_prix_bas_et_sources(tmp_path):
    d = tmp_path / "data" / "annonces"
    d.mkdir(parents=True)
    (tmp_path / "fiches").mkdir()
    (d / "old.yaml").write_text(yaml.safe_dump(a(62000, url="jinka", dpe=None)))
    (d / "b-figaro-01.yaml").write_text(yaml.safe_dump(a(61000, url="figaro", dpe="D")))
    (tmp_path / "data" / "annonces.json").write_text(json.dumps({"annonces": {"b-figaro-01": {}}}))
    assert fusionner("-figaro-", tmp_path) == [("b-figaro-01", "old")]
    o = yaml.safe_load((d / "old.yaml").read_text())
    assert o["faits"]["prix"] == 61000 and o["faits"]["dpe"] == "D" and o["source"]["autres_urls"] == ["figaro"]
    assert not (d / "b-figaro-01.yaml").exists()
