import json

import yaml

from agent.veille import liens


def test_verifier_marque_les_annonces_disparues(tmp_path, monkeypatch):
    (tmp_path / "data" / "annonces").mkdir(parents=True)
    for i, u in [("a", "https://www.orpi.com/a/"), ("b", "https://www.orpi.com/b/"), ("c", "https://www.leboncoin.fr/c")]:
        (tmp_path / "data" / "annonces" / f"{i}.yaml").write_text(yaml.safe_dump({"id": i, "source": {"url": u}, "faits": {}}))
    hist = {"annonces": {i: {"statut": "vue", "prix": 1, "evenements": []} for i in "abc"}}
    (tmp_path / "data" / "annonces.json").write_text(json.dumps(hist))
    monkeypatch.setattr(liens, "en_ligne", lambda u: u.endswith("/a/"))
    r = liens.verifier(tmp_path, pause=0, jour="2026-12-21")
    assert r["retirees"] == ["b"] and r["verifiees"] == 2  # leboncoin non testé
    h = json.loads((tmp_path / "data" / "annonces.json").read_text())["annonces"]
    assert h["b"]["statut"] == "retirée" and h["a"]["statut"] == "vue"
