"""Où se vendent les biens qui s'autofinanceraient ? Ventes DVF réelles sous le seuil d'autofinancement.

Pour chaque ville et typologie : seuil €/m² = prix max pour cash-flow ≥ 0 d'un bien type (scripts de calcul,
loyer = hypothèse de la fiche marché), puis ventes DVF des 2 dernières années à ≤ seuil (autofinancées) et
≤ seuil / 0,85 (« négociables » : à moins de 15 % du seuil), regroupées par rue.
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import yaml

from agent.calculs.cashflow import Bien, prix_max_cashflow_nul
from agent.config import RACINE, Hypotheses
from agent.marche import dvf
from agent.marche.biens_types import loyer_retenu

SURFACES = {"T1": 27, "T2": 43, "T3": 63}


def seuils(marche: dict, h: Hypotheses) -> dict[str, float]:
    """Prix max au m² pour un cash-flow ≥ 0, par typologie (bien type sans travaux, charges par défaut)."""
    grille = marche["loyers"]["hypothese_meuble_hc_eur_m2"]
    out = {}
    for t, s in SURFACES.items():
        if t not in grille:
            continue
        loyer = loyer_retenu(grille[t]["bas"], grille[t]["central"]) * s
        b = Bien(prix=50_000, surface=s, loyer_mensuel=loyer, charges_copro_annuelles=30 * s,
                 taxe_fonciere_annuelle=1.5 * loyer, mobilier=h.mobilier_par_typo.get(t, 6000),
                 vacance_mois=1.5 if t == "T1" else 1)
        p = prix_max_cashflow_nul(b, h)
        if p:
            out[t] = p / s
    return out


def analyser_ville(fichier: str, h: Hypotheses, racine: Path = RACINE) -> dict:
    m = yaml.safe_load((racine / "data" / "marches" / f"{fichier}.yaml").read_text(encoding="utf-8"))
    ventes = dvf.lire(racine / "data" / "dvf" / f"{m['code_insee']}.csv")
    der = max(v.annee for v in ventes)
    recentes = [v for v in ventes if v.annee >= der - 1]
    centre = ((m.get("dvf") or {}).get("par_distance_au_centre_2024_2025") or {}).get("centre")
    s = seuils(m, h)
    par_typo, rues = {}, defaultdict(lambda: {"auto": 0, "nego": 0, "prix_m2": [], "dist": []})
    for t, seuil in s.items():
        vt = [v for v in recentes if v.typologie == t]
        auto = [v for v in vt if v.prix_m2 <= seuil]
        nego = [v for v in vt if seuil < v.prix_m2 <= seuil / 0.85]
        par_typo[t] = {"seuil_m2": round(seuil), "ventes": len(vt), "autofinancees": len(auto), "negociables": len(nego)}
        for v, k in [(x, "auto") for x in auto] + [(x, "nego") for x in nego]:
            r = rues[v.voie or "(voie inconnue)"]
            r[k] += 1
            r["prix_m2"].append(v.prix_m2)
            if centre and v.lat is not None:
                r["dist"].append(dvf.distance_m(centre[0], centre[1], v.lat, v.lon))
    top = sorted(rues.items(), key=lambda kv: -(kv[1]["auto"] * 2 + kv[1]["nego"]))
    return {"ville": m["ville"], "periode": f"{der - 1}–{der}", "par_typo": par_typo,
            "qpv": (m.get("qpv") or {}).get("liste") if isinstance(m.get("qpv"), dict) else m.get("qpv"),
            "rues": [(nom, d["auto"], d["nego"], sorted(d["prix_m2"])[len(d["prix_m2"]) // 2],
                      (sorted(d["dist"])[len(d["dist"]) // 2] if d["dist"] else None)) for nom, d in top[:15]]}


def rapport(villes: list[str], h: Hypotheses, racine: Path = RACINE) -> str:
    L = ["# Où se vendent les biens qui s'autofinanceraient ?", "",
         "> Ventes réelles DVF (appartements anciens) des 2 dernières années disponibles. Seuil = prix max au m² pour un",
         "> cash-flow ≥ 0 d'un bien type sans travaux (loyers = hypothèses des fiches marché, confiance faible).",
         "> « Négociables » = vendues à moins de 15 % au-dessus du seuil. Ces ventes incluent des biens en mauvais état",
         "> ou occupés : une rue fréquente ici est une rue où **chercher**, pas une rue où acheter les yeux fermés.", ""]
    for f in villes:
        r = analyser_ville(f, h, racine)
        L += [f"## {r['ville']} ({r['periode']})", "", "| Typologie | Seuil €/m² | Ventes | Autofinancées | Négociables |",
              "|---|---:|---:|---:|---:|"]
        for t, d in r["par_typo"].items():
            L.append(f"| {t} | {d['seuil_m2']:,} | {d['ventes']} | {d['autofinancees']} ({d['autofinancees'] / max(d['ventes'], 1):.0%}) "
                     f"| {d['negociables']} |".replace(",", " "))
        L += ["", "**Rues où ces ventes se concentrent**", "", "| Rue | Autofinancées | Négociables | €/m² médian | Distance au centre |",
              "|---|---:|---:|---:|---:|"]
        for nom, a, n, pm, dist in r["rues"]:
            L.append(f"| {nom.title()} | {a} | {n} | {pm:,.0f} | {'—' if dist is None else f'{dist / 1000:.1f} km'} |".replace(",", " "))
        if r["qpv"]:
            L += ["", "Quartiers prioritaires de la commune (à recouper avec ces rues) : " + "; ".join(str(q) for q in r["qpv"]) + "."]
        L.append("")
    return "\n".join(L)
