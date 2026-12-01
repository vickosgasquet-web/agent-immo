"""Collecte automatique des données publiques d'une commune : INSEE (dossier complet) et Géorisques.

Ces fonctions lisent des pages et API publiques ; elles ne calculent rien d'autre que des extractions.
"""
from __future__ import annotations

import html as html_mod
import json
import re
import urllib.request
from datetime import date, datetime

INSEE_URL = "https://www.insee.fr/fr/statistiques/2011101?geo=COM-{code}"
GEORISQUES = "https://georisques.gouv.fr/api/v1"


def _get(url: str, timeout: int = 60) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "agent-immo/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8")


def _nombre(x: str) -> float | None:
    x = x.replace(" ", "").replace("\xa0", "").replace(" ", "").replace(",", ".").replace("–", "-")
    try:
        return float(x)
    except ValueError:
        return None


def tables_insee(page: str) -> dict[str, list[list[str]]]:
    """{code de tableau (ex. 'LOG T2'): lignes de cellules texte}."""
    res: dict[str, list[list[str]]] = {}
    for tb in re.findall(r"<table.*?</table>", page, re.S):
        cap = re.search(r"<caption[^>]*>(.*?)</caption>", tb, re.S)
        if not cap:
            continue
        titre = re.sub(r"\s+", " ", html_mod.unescape(re.sub("<[^>]+>", "", cap.group(1)))).strip()
        code = titre.split(" - ")[0].strip()
        lignes = []
        for row in re.findall(r"<tr.*?</tr>", tb, re.S):
            cells = [re.sub(r"\s+", " ", html_mod.unescape(re.sub("<[^>]+>", "", c))).strip()
                     for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.S)]
            lignes.append(cells)
        res.setdefault(code, lignes)
    return res


def _ligne(tables: dict, code: str, debut: str) -> list[str] | None:
    """Première ligne de DONNÉES (hors en-tête) dont la 1re cellule commence par `debut`."""
    for l in tables.get(code, [])[1:]:
        if l and l[0].startswith(debut):
            return l
    return None


def _entete(tables: dict, code: str) -> list[str]:
    return tables.get(code, [[]])[0]


def indicateurs_insee(page: str) -> dict:
    t = tables_insee(page)
    out: dict = {}
    # Population historique
    ent, pop = _entete(t, "POP T2"), _ligne(t, "POP T2", "Population")
    if pop:
        out["population"] = {re.sub(r"\D", "", a)[:4]: _nombre(v) for a, v in zip(ent[1:], pop[1:]) if _nombre(v)}
    # Part des logements vacants
    ent, vac = _entete(t, "LOG T2"), _ligne(t, "LOG T2", "Logements vacants")
    if vac:
        out["logements_vacants_pct"] = {a: _nombre(v) for a, v in zip(ent[1:], vac[1:])}
    # Statut d'occupation (dernier millésime : colonnes 5-6)
    loc, hlm = _ligne(t, "LOG T10", "Locataire"), _ligne(t, "LOG T10", "dont d'un logement HLM")
    if loc and len(loc) >= 7:
        out["locataires_pct_rp"] = _nombre(loc[6])
        out["anciennete_emmenagement_locataires_ans"] = _nombre(loc[-1])
    if hlm and len(hlm) >= 7:
        out["hlm_pct_rp"] = _nombre(hlm[6])
    for debut, cle in [("1 pièce", "rp_1_piece_pct"), ("2 pièces", "rp_2_pieces_pct")]:
        l = _ligne(t, "LOG T5", debut)
        if l:
            out[cle] = _nombre(l[-1])
    ent, cho = _entete(t, "EMP T4"), _ligne(t, "EMP T4", "Taux de chômage en %")
    if cho:
        out["chomage_15_64_pct"] = {a: _nombre(v) for a, v in zip(ent[1:], cho[1:])}
    l = _ligne(t, "EMP T1", "Élèves, étudiants")
    if l:
        out["etudiants_15_64_pct"] = _nombre(l[-1])
    l = _ligne(t, "FOR T1", "De 18 à 24 ans")
    if l:
        out["scolarises_18_24"] = _nombre(l[1])
    for debut, cle in [("Niveau de vie médian (en euros)", "niveau_vie_median_eur"), ("Taux de pauvreté", "taux_pauvrete_pct")]:
        l = _ligne(t, "REV T1", debut)
        if l:
            out[cle] = _nombre(l[-1])
    return out


def insee(code: str) -> dict:
    page = _get(INSEE_URL.format(code=code))
    return {"source": f"INSEE, Dossier complet COM-{code} ({INSEE_URL.format(code=code)})",
            "date_consultation": date.today().isoformat(), **indicateurs_insee(page)}


def _api(chemin: str) -> dict:
    return json.loads(_get(f"{GEORISQUES}/{chemin}"))


def georisques(code: str, centre: tuple[float, float] | None = None) -> dict:
    out: dict = {"source": "API Géorisques (georisques.gouv.fr/api/v1)", "date_consultation": date.today().isoformat()}
    r = _api(f"gaspar/risques?code_insee={code}")
    risques = []
    for d in r.get("data", []):
        for x in d.get("risques_detail", []):
            risques.append(x["libelle_risque_long"])
    out["risques_commune"] = risques
    s = _api(f"zonage_sismique?code_insee={code}")["data"]
    out["sismicite"] = s[0]["zone_sismicite"] if s else None
    rad = _api(f"radon?code_insee={code}")["data"]
    out["radon_classe"] = rad[0]["classe_potentiel"] if rad else None
    p = _api(f"gaspar/pprn?codeInsee={code}")
    out["pprn"] = [{"id": x["idGaspar"], "nom": x["libPpr"], "type": x["modeleProcedure"],
                    "modification": x.get("dateModification")} for x in p.get("content", [])]
    c = _api(f"gaspar/catnat?code_insee={code}&page_size=200")["data"]
    evs = sorted(c, key=lambda x: datetime.strptime(x["date_debut_evt"], "%d/%m/%Y"))
    cnt: dict[str, int] = {}
    for x in evs:
        cnt[x["libelle_risque_jo"]] = cnt.get(x["libelle_risque_jo"], 0) + 1
    out["catnat"] = {"total": len(evs), "par_type": cnt,
                     "derniers": [f'{x["date_debut_evt"]} {x["libelle_risque_jo"]}' for x in evs[-4:]]}
    if centre:
        rga = json.loads(_get(f"{GEORISQUES}/rga?latlon={centre[1]},{centre[0]}"))
        out["argiles_au_centre"] = rga.get("exposition")
    return out
