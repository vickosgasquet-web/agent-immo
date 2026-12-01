"""Rendu Markdown du bloc financier d'une analyse (réutilisé par les fiches)."""
from __future__ import annotations

from agent.calculs import capacite
from agent.calculs.cashflow import Analyse, prix_max_cashflow_nul
from agent.calculs.stress import ResultatStress
from agent.config import Hypotheses

LIBELLES = {
    "copro_non_recuperable": "Copro non récupérable",
    "copro_recuperable_pendant_vacance": "Copro récupérable payée pendant la vacance",
    "taxe_fonciere": "Taxe foncière",
    "pno": "Assurance PNO",
    "entretien": "Entretien (5 % loyers encaissés)",
    "cfe": "CFE",
    "gestion_agence": "Gestion agence (10 % loyers encaissés)",
    "comptable": "Expert-comptable (réel)",
}
NOMS_REGIMES = {"micro_bic": "Micro-BIC", "lmnp_reel": "LMNP réel",
                "micro_foncier": "Micro-foncier", "foncier_reel": "Foncier réel"}


def e(x: float) -> str:
    return f"{x:,.0f} €".replace(",", " ")


def e2(x: float) -> str:
    return f"{x:,.2f} €".replace(",", " ").replace(".", ",")


def pct(x: float) -> str:
    return f"{x * 100:.2f} %".replace(".", ",")


def bloc_financier(a: Analyse, stress: list[ResultatStress], h: Hypotheses, apport_total: float,
                   reserve: float) -> str:
    b, f = a.bien, a.financement
    L: list[str] = []
    L += ["#### Coût et financement", "", "| Poste | Montant |", "|---|---|",
          f"| Prix d'achat | {e(b.prix)} |"]
    if b.frais_agence:
        L.append(f"| Frais d'agence (non inclus) | {e(b.frais_agence)} |")
    L += [f"| Frais de notaire ({pct(h.frais_notaire_pct)}) | {e(f.frais_notaire)} |",
          f"| Travaux (probable) | {e(b.travaux)} |",
          f"| Mobilier | {e(b.mobilier)} |",
          f"| Frais de dossier | {e(f.frais_dossier)} |",
          f"| Garantie ({pct(h.garantie_pct)} de l'emprunt) | {e(f.garantie)} |",
          f"| **Coût total** | **{e(f.cout_total)}** |",
          f"| Apport alloué | {e(f.apport)} |",
          f"| **Emprunt** ({h.duree_annees} ans, {pct(h.taux_credit)}) | **{e(f.emprunt)}** |",
          f"| Mensualité crédit | {e2(f.mensualite_credit)} |",
          f"| Assurance ({pct(h.taux_assurance)}/an) | {e2(f.mensualite_assurance)} |",
          f"| **Mensualité totale** | **{e2(f.mensualite_totale)}** |", ""]

    L += ["#### Loyers", "",
          f"- Loyer HC retenu : {e(b.loyer_mensuel)}/mois → {e(a.loyers_theoriques)}/an théorique",
          f"- Vacance : {str(b.vacance_mois).replace('.', ',').removesuffix(',0')} mois/an → **{e(a.loyers_encaisses)}/an encaissés**",
          f"- Rendement brut (loyer × 12 / prix) : **{pct(a.rendement_brut)}**", ""]

    regs = list(a.regimes.values())
    L += ["#### Charges annuelles du propriétaire et cash-flow", "",
          "| Poste | " + " | ".join(NOMS_REGIMES[r.nom] for r in regs) + " |",
          "|---|" + "---:|" * len(regs)]
    cles: list[str] = []
    for r in regs:
        cles += [k for k in r.charges_annuelles if k not in cles]
    for k in cles:
        L.append(f"| {LIBELLES.get(k, k)} | " + " | ".join(e(r.charges_annuelles.get(k, 0)) for r in regs) + " |")
    L += ["| **Total charges** | " + " | ".join(f"**{e(r.total_charges)}**" for r in regs) + " |",
          "| Crédit + assurance (an) | " + " | ".join(e(f.mensualite_totale * 12) for _ in regs) + " |",
          "| **Cash-flow avant impôt /mois** | " + " | ".join(f"**{e2(r.cf_avant_impot_mensuel)}**" for r in regs) + " |",
          "| Impôt + PS année 1 | " + " | ".join(e(r.impot_annee1) for r in regs) + " |",
          f"| Impôt + PS moyen ({h.horizon_impot_ans} ans) | " + " | ".join(e(r.impot_moyen) for r in regs) + " |",
          "| **Cash-flow après impôt /mois** | " + " | ".join(f"**{e2(r.cf_apres_impot_mensuel)}**" for r in regs) + " |",
          "| Rendement net (avant impôt / coût total) | " + " | ".join(pct(r.rendement_net) for r in regs) + " |",
          "| Rendement net-net | " + " | ".join(pct(r.rendement_net_net) for r in regs) + " |", "",
          f"Meilleur régime : **{NOMS_REGIMES[a.meilleur.nom]}** → cash-flow après impôt "
          f"**{e2(a.meilleur.cf_apres_impot_mensuel)}/mois**.", ""]
    pmax = prix_max_cashflow_nul(b, h)
    if pmax is None:
        L += ["**Prix d'achat maximal pour un cash-flow ≥ 0 : aucun** — même à prix quasi nul, "
              "loyer et charges ne le permettent pas.", ""]
    else:
        L += [f"**Prix d'achat maximal pour un cash-flow ≥ 0** (tout le reste inchangé) : **{e(pmax)}** "
              f"({pct(pmax / b.prix - 1)} vs prix affiché) — rendement brut correspondant "
              f"{pct(a.loyers_theoriques / pmax)}.", ""]

    L += ["#### Tests de résistance (chacun seul, meilleur régime, après impôt)", "",
          "| Test | Cash-flow /mois | Tient (≥ 0) ? |", "|---|---:|:---:|"]
    for s in stress:
        L.append(f"| {s.nom} | {e2(s.cf_apres_impot_mensuel)} | {'✅' if s.tient else '❌'} |")
    L.append("")

    cap_avant = capacite.capacite_emprunt(h, loyer_nouveau=b.loyer_mensuel)
    h2 = capacite.apres_achat(h, f.mensualite_totale, b.loyer_mensuel)
    L += ["#### Impact sur la capacité d'emprunt", "",
          f"- Capacité pour ce bien (loyer pondéré à {pct(h.ponderation_loyers)}) : {e(cap_avant)} "
          f"→ emprunt {'✅ dans la limite' if f.emprunt <= cap_avant else '❌ AU-DESSUS'}",
          f"- Taux d'endettement après achat : **{pct(capacite.taux_endettement(h2))}** "
          f"(max {pct(h.taux_endettement_max)})",
          f"- Capacité restante pour un 2ᵉ bien (hors loyer de ce 2ᵉ bien) : {e(capacite.capacite_emprunt(h2))}",
          f"- Apport restant après achat (hors réserve de {e(reserve)}) : "
          f"{e(apport_total - reserve - f.apport)}", ""]
    return "\n".join(L)
