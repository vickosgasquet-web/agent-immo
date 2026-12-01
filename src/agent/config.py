"""Chargement de config/profil.yaml et config/parametres.yaml en un objet Hypotheses."""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Hypotheses:
    # Crédit
    taux_credit: float = 0.039
    duree_annees: int = 25
    taux_assurance: float = 0.003
    # Acquisition
    frais_notaire_pct: float = 0.08
    garantie_pct: float = 0.012
    frais_dossier: float = 1000.0
    apport_max_par_bien: float = 20000.0
    # Charges
    part_copro_non_recuperable: float = 0.60
    pno_mensuelle: float = 12.0
    cfe_annuelle: float = 300.0
    comptable_annuel: float = 400.0
    entretien_pct: float = 0.05
    gestion_agence: bool = False
    gestion_agence_pct: float = 0.10
    # Fiscalité
    tmi: float = 0.11
    ps_lmnp: float = 0.186
    ps_foncier: float = 0.172
    micro_bic_abattement: float = 0.50
    micro_bic_plafond: float = 77700.0
    micro_foncier_abattement: float = 0.30
    micro_foncier_plafond: float = 15000.0
    part_bati: float = 0.85
    duree_amort_bati: int = 30
    duree_amort_travaux: int = 10
    duree_amort_mobilier: int = 7
    horizon_impot_ans: int = 10
    # Capacité
    revenu_net_mensuel: float = 1950.0
    credits_en_cours_mensuels: float = 0.0
    loyers_existants_mensuels: float = 0.0
    taux_endettement_max: float = 0.35
    ponderation_loyers: float = 0.70
    # Stress
    stress_hausse_taux: float = 0.01
    stress_baisse_loyer: float = 0.10
    stress_vacance_mois: float = 2.0
    # Divers (non utilisés dans les calculs purs)
    mobilier_par_typo: dict = field(default_factory=dict, compare=False)

    def avec(self, **kw) -> "Hypotheses":
        return replace(self, **kw)


def charger(racine: Path = RACINE) -> Hypotheses:
    profil = yaml.safe_load((racine / "config" / "profil.yaml").read_text(encoding="utf-8"))
    p = yaml.safe_load((racine / "config" / "parametres.yaml").read_text(encoding="utf-8"))
    acq, ch, fi, ca, st = p["acquisition"], p["charges"], p["fiscalite"], p["capacite"], p["stress"]
    am = fi["amortissement"]
    return Hypotheses(
        taux_credit=profil["credit"]["taux_annuel"],
        duree_annees=profil["credit"]["duree_annees"],
        taux_assurance=profil["credit"]["taux_assurance_annuel"],
        frais_notaire_pct=acq["frais_notaire_pct"],
        garantie_pct=acq["garantie_pct_emprunt"],
        frais_dossier=acq["frais_dossier"],
        apport_max_par_bien=profil["apport"]["max_par_bien"],
        part_copro_non_recuperable=ch["part_copro_non_recuperable"],
        pno_mensuelle=ch["pno_mensuelle"],
        cfe_annuelle=ch["cfe_annuelle"],
        comptable_annuel=ch["comptable_annuel"],
        entretien_pct=ch["entretien_pct_loyers"],
        gestion_agence=profil["gestion"]["mode"] == "agence",
        gestion_agence_pct=ch["gestion_agence_pct_loyers"],
        tmi=profil["foyer_fiscal"]["tmi"],
        ps_lmnp=fi["ps_lmnp"],
        ps_foncier=fi["ps_foncier"],
        micro_bic_abattement=fi["micro_bic_abattement"],
        micro_bic_plafond=fi["micro_bic_plafond"],
        micro_foncier_abattement=fi["micro_foncier_abattement"],
        micro_foncier_plafond=fi["micro_foncier_plafond"],
        part_bati=am["part_bati"],
        duree_amort_bati=am["duree_bati_ans"],
        duree_amort_travaux=am["duree_travaux_ans"],
        duree_amort_mobilier=am["duree_mobilier_ans"],
        horizon_impot_ans=fi["horizon_moyenne_impot_ans"],
        revenu_net_mensuel=profil["revenus"]["revenu_net_mensuel"],
        credits_en_cours_mensuels=profil["emprunteur"]["credits_en_cours_mensuels"],
        loyers_existants_mensuels=profil["emprunteur"]["loyers_existants_mensuels"],
        taux_endettement_max=ca["taux_endettement_max"],
        ponderation_loyers=ca["ponderation_loyers"],
        stress_hausse_taux=st["hausse_taux_points"],
        stress_baisse_loyer=st["baisse_loyer_pct"],
        stress_vacance_mois=st["vacance_mois"],
        mobilier_par_typo=acq["mobilier"],
    )
