"""Le calculateur JavaScript du tableau de bord doit donner EXACTEMENT les résultats des scripts Python."""
import json
import shutil
import subprocess
from dataclasses import asdict, replace
from pathlib import Path

import pytest

from agent.calculs.cashflow import Bien, analyser, prix_max_cashflow_nul
from agent.config import charger

JS = Path(__file__).resolve().parents[1] / "src" / "agent" / "calcul.js"


def hyp_js(h):
    d = asdict(h)
    d.pop("mobilier_par_typo", None)
    return d


def bien_js(b):
    d = asdict(b)
    d["travaux_haut"] = None
    return d


CAS = [
    Bien(prix=85_000, loyer_mensuel=520, charges_copro_annuelles=900, taxe_fonciere_annuelle=750, travaux=5_000, mobilier=6_000),
    Bien(prix=60_000, loyer_mensuel=400, charges_copro_annuelles=600, taxe_fonciere_annuelle=450, travaux=3_000, mobilier=4_000, vacance_mois=1.5),
    Bien(prix=59_000, loyer_mensuel=430, charges_copro_annuelles=200, taxe_fonciere_annuelle=645, meuble=False),
    Bien(prix=65_000, loyer_mensuel=1_050, charges_copro_annuelles=1_500, taxe_fonciere_annuelle=1_300, travaux=25_000, mobilier=9_000),
    Bien(prix=150_000, loyer_mensuel=600, charges_copro_annuelles=1_200, taxe_fonciere_annuelle=900, frais_agence=5_000, mobilier=6_000),
]


@pytest.mark.skipif(not shutil.which("node"), reason="node absent")
@pytest.mark.parametrize("agence", [False, True])
def test_parite_python_js(agence, tmp_path):
    h = charger().avec(gestion_agence=agence)
    entree = [{"b": bien_js(b), "h": hyp_js(h)} for b in CAS]
    f = tmp_path / "cas.json"
    f.write_text(json.dumps(entree))
    code = (f"const C=require({json.dumps(str(JS))});const cas=require({json.dumps(str(f))});"
            "console.log(JSON.stringify(cas.map(x=>{const r=C.analyser(x.b,x.h);return {cout:r.cout_total,emprunt:r.emprunt,"
            "mens:r.mensualite_totale,regimes:r.regimes.map(g=>[g.nom,g.cf_avant,g.impot_moyen,g.cf_apres]),pmax:C.prixMax(x.b,x.h)}})))")
    js = json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout)
    for b, r in zip(CAS, js):
        a = analyser(b, h)
        assert r["cout"] == pytest.approx(a.financement.cout_total, abs=0.01)
        assert r["emprunt"] == pytest.approx(a.financement.emprunt, abs=0.01)
        assert r["mens"] == pytest.approx(a.financement.mensualite_totale, abs=0.001)
        assert [g[0] for g in r["regimes"]] == list(a.regimes)
        for nom, cfa, imp, cfp in r["regimes"]:
            g = a.regimes[nom]
            assert (cfa, imp, cfp) == pytest.approx((g.cf_avant_impot_mensuel, g.impot_moyen, g.cf_apres_impot_mensuel), abs=0.01)
        p = prix_max_cashflow_nul(b, h)
        assert (r["pmax"] is None) == (p is None) and (p is None or r["pmax"] == pytest.approx(p, abs=0.01))
