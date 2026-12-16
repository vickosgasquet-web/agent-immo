"""Rapport imprimable (HTML → PDF) : méthode de notation + sélection des meilleures annonces avec fiche technique."""
from __future__ import annotations

import html
import json
from datetime import date
from pathlib import Path

import yaml

from agent.analyse import analyser_annonce, charger_annonce
from agent.config import RACINE, charger
from agent.dashboard import DEPOT_FICHES

NOMS_REGIMES = {"micro_bic": "LMNP micro-BIC", "lmnp_reel": "LMNP réel", "micro_foncier": "micro-foncier (nu)",
                "foncier_reel": "foncier réel (nu)"}


def e(x) -> str:
    return html.escape(str(x if x is not None else "—"))


def eur(x) -> str:
    return "—" if x is None else f"{x:,.0f} €".replace(",", " ")


def pc(x, signe=True) -> str:
    return "—" if x is None else (f"{x * 100:+.0f} %" if signe else f"{x * 100:.1f} %").replace(".", ",")


def selection(racine: Path, n: int = 8) -> list[str]:
    hist = json.loads((racine / "data" / "annonces.json").read_text(encoding="utf-8"))["annonces"]
    cands = [(k, v) for k, v in hist.items() if v.get("analyse") and v["analyse"].get("prix_max_cf0")
             and (v["analyse"]["classement"] != "Poubelle" or "opportunité" in v["analyse"]["badges"])
             and not any("sans fiche marché" in x for x in v["analyse"].get("alertes", []))]
    cands.sort(key=lambda kv: -(kv[1]["analyse"]["prix_max_cf0"] / kv[1]["prix"]))
    return [k for k, _ in cands[:n]]


def fiche_bien(r: dict, rang: int, lien_fiche: bool = True) -> str:
    a, f, n = r["annonce"], r["annonce"]["faits"], r["note"]
    an, fin, m = r["analyse"], r["analyse"].financement, r["analyse"].meilleur
    src = a.get("source") or {}
    ref, lo, tr = r["reference_dvf"], r["loyer"], r["travaux"]
    pmax = r["prix_max_cf0"]
    titre = f.get("titre") or f"{f['pieces']} pièce(s) {f['surface']} m²"
    infos = [("Prix affiché", eur(f["prix"])), ("Surface / pièces", f"{f['surface']} m² · {f['pieces']} p."),
             ("Prix au m²", eur(f["prix"] / f["surface"])), ("DPE / GES", f"{f.get('dpe') or 'inconnu'} / {f.get('ges') or 'inconnu'}"),
             ("Étage", "inconnu" if f.get("etage") is None else f"{f['etage']}{' (ascenseur)' if f.get('ascenseur') else ''}"),
             ("Charges copro", eur(f.get("charges_copro_annuelles")) + "/an" if f.get("charges_copro_annuelles") is not None else "inconnues"),
             ("Taxe foncière", eur(f.get("taxe_fonciere")) if f.get("taxe_fonciere") is not None else "inconnue"),
             ("Lots", e(f.get("nb_lots"))), ("Occupation", ("loué — " + str(f.get("bail_connu") or "bail inconnu")) if f.get("occupe") else "libre")]
    chiffres = [("Coût total (frais, mobilier, travaux)", eur(fin.cout_total)), ("Apport / emprunt", f"{eur(fin.apport)} / {eur(fin.emprunt)}"),
                ("Mensualité (assurance incluse)", eur(fin.mensualite_totale)), ("Loyer retenu HC", eur(lo["retenu"]) + "/mois"),
                ("Rendement brut", pc(an.rendement_brut, False)), ("Régime le plus favorable", NOMS_REGIMES.get(m.nom, m.nom)),
                ("<b>Cash-flow après impôt</b>", f"<b>{m.cf_apres_impot_mensuel:.0f} €/mois</b>"),
                ("<b>Prix max pour s'autofinancer</b>", f"<b>{eur(pmax)}</b> ({pc(pmax / f['prix'] - 1) if pmax else '—'})")]
    stress = "".join(f"<li>{e(s.nom)} : {s.cf_apres_impot_mensuel:.0f} €/mois</li>" for s in r["stress"])
    vig = [*n.drapeaux_rouges, *n.alertes] + ([f"Infos manquantes : {', '.join(n.infos_manquantes)}"] if n.infos_manquantes else [])
    ev = a.get("evaluation") or {}
    lien = src.get("url")
    return f"""
<section class="bien">
  <div class="bhead"><span class="rang">{rang}</span><div><h3>{e(titre)}</h3>
  <p class="loc">{e(f['ville'])}{' · ' + e(f.get('quartier')) if f.get('quartier') else ''} · {e(n.classement)} · note {n.total:.0f}/100</p></div></div>
  <p class="verdict">{e(n.raison)}</p>
  <div class="cols">
    <div><h4>Fiche technique (annonce)</h4><table>{''.join(f'<tr><td>{k}</td><td>{v}</td></tr>' for k, v in infos)}</table>
      {f'<p class="desc">{e(f.get("description"))}</p>' if f.get('description') else ''}</div>
    <div><h4>Chiffres (scripts de l'agent)</h4><table>{''.join(f'<tr><td>{k}</td><td>{v}</td></tr>' for k, v in chiffres)}</table>
      <p class="small">Loyer : {e(lo.get('source', ''))}. Travaux retenus : {eur(tr['probable'])} (confiance {e(tr['confiance'])}).
      Ventes comparables (DVF, {e(ref['base'])}, {ref['n']} ventes) : médiane {eur(ref['mediane'])}/m².</p></div>
  </div>
  <div class="cols">
    <div><h4>Tests de résistance</h4><ul>{stress}</ul></div>
    <div><h4>Points de vigilance</h4><ul>{''.join(f'<li>{e(v)}</li>' for v in vig) or '<li>Aucun signalé</li>'}</ul></div>
  </div>
  {('<h4>Points forts</h4><ul>' + ''.join(f'<li>{e(p)}</li>' for p in ev['points_forts']) + '</ul>') if ev.get('points_forts') else ''}
  <p class="liens">{f'<a href="{e(lien)}">Voir l’annonce ↗</a> <span class="url">{e(lien)}</span>' if lien else 'Lien d’origine absent'}
  {f'· <a href="{DEPOT_FICHES}{e(a["id"])}.md">Fiche d’analyse complète</a>' if lien_fiche else ''}</p>
</section>"""


def rapport(racine: Path = RACINE) -> str:
    h = charger(racine)
    hist = json.loads((racine / "data" / "annonces.json").read_text(encoding="utf-8"))["annonces"]
    nb_yaml = len([p for p in (racine / "data" / "annonces").glob("*.yaml") if p.stem != "MODELE"])
    analysees = [v for v in hist.values() if v.get("analyse")]
    cl = lambda c: sum(1 for v in analysees if v["analyse"]["classement"] == c)
    ids = selection(racine)
    res = [analyser_annonce(charger_annonce(racine / "data" / "annonces" / f"{i}.yaml"), h, racine) for i in ids]
    zones = []
    for p in sorted((racine / "data" / "marches").glob("*.yaml")):
        m = yaml.safe_load(p.read_text(encoding="utf-8"))
        pa = m["dvf"]["par_annee"]
        der = str(max(int(k) for k in pa))
        vac = m["insee"].get("logements_vacants_pct", {})
        zones.append((m["ville"], pa[der]["mediane_eur_m2"], vac[sorted(vac)[-1]] if vac else None, m["insee"].get("locataires_pct_rp")))
    zones.sort(key=lambda z: z[1])
    recap = "".join(
        f"<tr><td>{i + 1}</td><td>{e(r['annonce']['faits']['ville'])}</td><td>{e(r['annonce']['faits'].get('quartier') or '—')}</td>"
        f"<td>{r['annonce']['faits']['pieces']} p · {r['annonce']['faits']['surface']} m²</td><td>{eur(r['annonce']['faits']['prix'])}</td>"
        f"<td>{r['analyse'].meilleur.cf_apres_impot_mensuel:.0f} €</td><td>{eur(r['prix_max_cf0'])}</td>"
        f"<td>{pc(r['prix_max_cf0'] / r['annonce']['faits']['prix'] - 1)}</td></tr>" for i, r in enumerate(res))
    fiches = "".join(fiche_bien(r, i + 1) for i, r in enumerate(res))
    zt = "".join(f"<tr><td>{e(v)}</td><td>{eur(p)}</td><td>{'—' if va is None else str(va).replace('.', ',') + ' %'}</td>"
                 f"<td>{'—' if lc is None else str(lc).replace('.', ',') + ' %'}</td></tr>" for v, p, va, lc in zones)
    css = (Path(__file__).with_name("rapport_pdf.css")).read_text(encoding="utf-8")
    return f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Investissement locatif — sélection</title>
<style>{css}</style></head><body>
<header class="cover">
  <p class="kicker">Recherche d'investissement locatif · Hérault & Gard</p>
  <h1>Aucune annonce ne s'autofinance au prix affiché : {len(res)} biens méritent une offre ou un examen</h1>
  <p class="lead">{nb_yaml} annonces Jinka lues le {date.today().strftime('%d/%m/%Y')}, {len(analysees)} analysées
  (les autres sont dans des communes sans étude de marché). Résultat : {cl('À visiter')} à visiter, {cl('À surveiller')} à surveiller ou négocier,
  {cl('Poubelle')} écartées. Ce document explique la méthode, puis détaille la sélection.</p>
</header>

<h2>1. Le principe : un bien doit se payer tout seul</h2>
<p>L'objectif est d'acheter des appartements dont le loyer couvre <b>toutes</b> les dépenses — crédit, charges, taxe foncière,
assurance, entretien, impôts — pour pouvoir en enchaîner plusieurs. L'indicateur central est donc le <b>cash-flow mensuel
après impôt</b> : ce qui reste chaque mois une fois tout payé. Il doit être ≥ 0. L'agent est volontairement prudent :
mieux vaut rater une affaire moyenne que se faire séduire par un mauvais bien.</p>
<div class="formule">Cash-flow = loyers encaissés (11 mois sur 12) − charges − mensualité du crédit − impôts</div>

<h2>2. Les hypothèses de calcul</h2>
<table class="grid2">
<tr><td>Crédit</td><td>{h.taux_credit * 100:.2f} % sur {h.duree_annees} ans, assurance {h.taux_assurance * 100:.2f} %/an ; garantie 1,2 % + 1 000 € de dossier</td></tr>
<tr><td>Apport</td><td>frais de notaire + mobilier + travaux, plafonné à {eur(h.apport_max_par_bien)} par bien (une réserve de sécurité n'est jamais investie)</td></tr>
<tr><td>Frais d'achat</td><td>notaire 8 % du prix (ancien, droits de mutation relevés en 2025)</td></tr>
<tr><td>Loyer</td><td>meublé hors charges, estimé au m² à partir des données de marché (prudent : entre fourchette basse et centrale) ;
au-delà d'une surface courante, les m² supplémentaires comptent pour moitié. <b>Bien vendu loué : loyer réel du bail.</b></td></tr>
<tr><td>Charges</td><td>copropriété non récupérable, taxe foncière (1,5 mois de loyer si inconnue), assurance propriétaire 12 €/mois,
entretien 5 % des loyers, CFE 300 €/an, comptable 400 €/an au régime réel, 1 mois de vacance par an (1,5 pour un studio)</td></tr>
<tr><td>Impôts</td><td>meublé (LMNP) : micro-BIC ou régime réel avec amortissements, le plus favorable est retenu ;
prélèvements sociaux 18,6 % (2026) ; tranche d'imposition 11 %</td></tr>
<tr><td>Tests de résistance</td><td>taux +1 point, loyer −10 %, 2 mois de vacance, travaux plus chers que prévu</td></tr>
</table>

<h2>3. Les sources</h2>
<ul class="sources">
<li><b>Prix réels de vente</b> : base DVF de l'État (ventes notariées 2021–2025), comparables dans un rayon de 500 m à 1 km.</li>
<li><b>Démographie, vacance, chômage, part de locataires</b> : INSEE, recensement 2023.</li>
<li><b>Risques</b> (inondation, argiles, séisme) : Géorisques. <b>Quartiers prioritaires</b> : INSEE 2024.</li>
<li><b>Loyers</b> : carte des loyers du ministère 2025, observatoires et annonces de location — c'est la donnée la <b>moins sûre</b>, à confirmer bien par bien.</li>
<li><b>Annonces</b> : alertes Jinka, avec ouverture de l'annonce d'origine. Une information absente de l'annonce n'est jamais inventée : elle est marquée « inconnue » et remplacée par une valeur prudente.</li>
</ul>

<h2>4. La grille de notation (/100)</h2>
<table class="grille">
<tr><th>Critère</th><th>Points</th><th>Comment</th></tr>
<tr><td>Cash-flow après impôt</td><td>25</td><td>0 point à −50 €/mois, 12 à 0 €, 25 à +150 €</td></tr>
<tr><td>Résistance aux tests</td><td>10</td><td>2,5 points par test où le cash-flow reste ≥ 0</td></tr>
<tr><td>Prix vs ventes réelles (DVF)</td><td>15</td><td>15 points si 15 % sous la médiane du secteur, 0 si 10 % au-dessus</td></tr>
<tr><td>Demande locative</td><td>15</td><td>ville (vacance, locataires) + quartier + typologie</td></tr>
<tr><td>DPE et travaux</td><td>10</td><td>DPE A–C 6 pts … G 0 ; + travaux faibles par rapport au prix</td></tr>
<tr><td>Dynamique de la ville</td><td>10</td><td>population, tendance des prix, emploi et projets</td></tr>
<tr><td>Copropriété</td><td>5</td><td>charges, travaux votés, santé (plafonné sans procès-verbaux d'AG)</td></tr>
<tr><td>Facilité de revente</td><td>5</td><td>typologie, étage, emplacement</td></tr>
<tr><td>Pénalités</td><td>jusqu'à −15</td><td>zone inondable, quartier prioritaire, nuisances, argiles, submersion</td></tr>
</table>
<p><b>Éliminés d'office</b> : cash-flow &lt; −50 €/mois, DPE G sans décote suffisante, gros œuvre ou copropriété en difficulté,
viager, bien loué sans information sur le bail, hors budget. <b>Classement</b> : à visiter (≥ 70, rien de manquant),
à surveiller (55–69 ou informations manquantes), <b>à négocier</b> (le bien s'autofinancerait avec moins de 15 % de remise),
écarté. Badge <b>opportunité</b> : au moins 15 % sous le prix du secteur, à moins de 1,5 km du centre, peu de travaux annoncés.</p>

<h2>5. Les marchés étudiés</h2>
<p>Prix médian des appartements anciens vendus en 2025 (DVF), logements vacants et part de locataires (INSEE). Plus le prix au m²
est bas, plus l'autofinancement est possible : Béziers est la seule ville où il reste atteignable sans remise extrême.</p>
<table class="zones"><tr><th>Commune</th><th>Prix médian /m²</th><th>Logements vacants</th><th>Locataires</th></tr>{zt}</table>

<h2 class="break">6. La sélection</h2>
<p>Les {len(res)} biens les plus proches de l'autofinancement, classés par remise nécessaire. « Prix max » = prix d'achat
au-delà duquel le bien coûte de l'argent chaque mois ; c'est la base d'une offre.</p>
<table class="recap"><tr><th>#</th><th>Ville</th><th>Quartier</th><th>Bien</th><th>Prix</th><th>Cash-flow</th><th>Prix max</th><th>Remise</th></tr>{recap}</table>
<p class="small">Avant toute offre : confirmer le loyer (2–3 annonces de location comparables), obtenir taxe foncière, charges et
procès-verbaux d'AG, vérifier l'adresse (quartier prioritaire, zone inondable), visiter. Ce document est une analyse chiffrée,
pas un conseil en investissement ; un courtier peut confirmer le financement.</p>
{fiches}
<footer>Généré le {date.today().strftime('%d/%m/%Y')} par l'agent immo (calculs par scripts testés). Données : DVF, INSEE, Géorisques, carte des loyers, annonces Jinka.</footer>
</body></html>"""


def generer(racine: Path = RACINE) -> tuple[Path, Path]:
    out = racine / "docs" / f"rapport-selection-{date.today().isoformat()}"
    html_path = out.with_suffix(".html")
    html_path.write_text(rapport(racine), encoding="utf-8")
    return html_path, out.with_suffix(".pdf")
