from pathlib import Path

import yaml

from agent.config import charger
from agent.marche.rendu import fiche, synthese_zones

RACINE = Path(__file__).resolve().parents[1]


def test_toutes_les_fiches_se_rendent():
    h = charger()
    marches = [yaml.safe_load(f.read_text(encoding="utf-8")) for f in sorted((RACINE / "data/marches").glob("*.yaml"))]
    assert marches
    for m in marches:
        if "en_bref" in m:
            md = fiche(m, h)
            assert "## 1. FAITS" in md and "## 2. HYPOTHÈSES" in md and "## Sources" in md
    s = synthese_zones(marches, h)
    assert s.count("\n| [") == len(marches)
