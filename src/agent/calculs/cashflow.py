"""Coût total, financement, charges, cash-flow et rendements d'un bien.

Conventions (documentées dans CLAUDE.md) :
- Les loyers sont hors charges (HC). Les charges de copro récupérables sont
  remboursées par le locataire, sauf pendant la vacance (payées par le propriétaire).
- Frais de notaire calculés sur le prix d'achat (prudent si le prix est FAI).
- Apport alloué par défaut = min(notaire + mobilier + travaux, apport max par bien).
- Garantie = % de l'emprunt, elle-même financée par l'emprunt (résolution exacte).
- Cash-flow « année type » : loyers et charges constants, crédit à mensualité constante.
  L'impôt retenu est la moyenne sur l'horizon (10 ans par défaut).
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

from agent.calculs import credit, fiscalite
from agent.config import Hypotheses

MICRO_BIC = "micro_bic"
LMNP_REEL = "lmnp_reel"
MICRO_FONCIER = "micro_foncier"
FONCIER_REEL = "foncier_reel"


@dataclass(frozen=True)
class Bien:
    prix: float                       # prix d'achat (FAI si l'agence est incluse)
    loyer_mensuel: float              # HC, meublé si meuble=True
    charges_copro_annuelles: float
    taxe_fonciere_annuelle: float
    surface: float = 0.0
    meuble: bool = True
    frais_agence: float = 0.0         # seulement si NON inclus dans le prix
    travaux: float = 0.0              # fourchette « probable »
    travaux_haut: float | None = None  # pour le test de stress
    mobilier: float = 0.0
    vacance_mois: float = 1.0
    apport: float | None = None       # None = règle par défaut


@dataclass(frozen=True)
class Financement:
    frais_notaire: float
    frais_dossier: float
    garantie: float
    cout_total: float
    apport: float
    emprunt: float
    mensualite_credit: float
    mensualite_assurance: float

    @property
    def mensualite_totale(self) -> float:
        return self.mensualite_credit + self.mensualite_assurance


@dataclass(frozen=True)
class Regime:
    nom: str
    charges_annuelles: dict[str, float]
    impot_annee1: float
    impot_moyen: float
    cf_avant_impot_mensuel: float
    cf_apres_impot_mensuel: float
    rendement_net: float
    rendement_net_net: float

    @property
    def total_charges(self) -> float:
        return sum(self.charges_annuelles.values())


@dataclass(frozen=True)
class Analyse:
    bien: Bien
    financement: Financement
    loyers_theoriques: float
    loyers_encaisses: float
    rendement_brut: float
    regimes: dict[str, Regime] = field(default_factory=dict)

    @property
    def meilleur(self) -> Regime:
        return max(self.regimes.values(), key=lambda r: r.cf_apres_impot_mensuel)


def financement(bien: Bien, h: Hypotheses) -> Financement:
    notaire = bien.prix * h.frais_notaire_pct
    hors_garantie = (bien.prix + bien.frais_agence + notaire + bien.travaux + bien.mobilier
                     + h.frais_dossier)
    if bien.apport is not None:
        apport = bien.apport
    else:
        apport = min(notaire + bien.mobilier + bien.travaux, h.apport_max_par_bien)
    emprunt = max(hors_garantie - apport, 0.0) / (1 - h.garantie_pct)
    garantie = emprunt * h.garantie_pct
    n = h.duree_annees * 12
    return Financement(
        frais_notaire=notaire,
        frais_dossier=h.frais_dossier,
        garantie=garantie,
        cout_total=hors_garantie + garantie,
        apport=apport,
        emprunt=emprunt,
        mensualite_credit=credit.mensualite_hors_assurance(emprunt, h.taux_credit, n),
        mensualite_assurance=credit.assurance_mensuelle(emprunt, h.taux_assurance),
    )


def _amortissements(bien: Bien, f: Financement, h: Hypotheses, annees: int) -> list[float]:
    base_bati = (bien.prix + bien.frais_agence + f.frais_notaire + f.garantie + f.frais_dossier) * h.part_bati
    res = []
    for a in range(1, annees + 1):
        v = base_bati / h.duree_amort_bati if a <= h.duree_amort_bati else 0.0
        v += bien.travaux / h.duree_amort_travaux if a <= h.duree_amort_travaux else 0.0
        v += bien.mobilier / h.duree_amort_mobilier if a <= h.duree_amort_mobilier else 0.0
        res.append(v)
    return res


def analyser(bien: Bien, h: Hypotheses) -> Analyse:
    f = financement(bien, h)
    mois_loues = 12 - bien.vacance_mois
    loyers_theo = bien.loyer_mensuel * 12
    loyers_enc = bien.loyer_mensuel * mois_loues
    copro = bien.charges_copro_annuelles
    copro_recup = copro * (1 - h.part_copro_non_recuperable)
    charges_recuperees_encaissees = copro_recup * mois_loues / 12

    communes = {
        "copro_non_recuperable": copro * h.part_copro_non_recuperable,
        "copro_recuperable_pendant_vacance": copro_recup * bien.vacance_mois / 12,
        "taxe_fonciere": bien.taxe_fonciere_annuelle,
        "pno": h.pno_mensuelle * 12,
        "entretien": h.entretien_pct * loyers_enc,
    }
    if bien.meuble:
        communes["cfe"] = h.cfe_annuelle
    if h.gestion_agence:
        communes["gestion_agence"] = h.gestion_agence_pct * loyers_enc

    credit_annuel = f.mensualite_totale * 12
    horizon = h.horizon_impot_ans
    tableau = credit.tableau_annuel(f.emprunt, h.taux_credit, h.duree_annees * 12)
    interets = [l.interets for l in tableau[:horizon]]
    interets += [0.0] * (horizon - len(interets))
    assurance_annuelle = f.mensualite_assurance * 12

    def regime(nom: str, charges: dict[str, float], impots: list[float]) -> Regime:
        total = sum(charges.values())
        cf_avant = (loyers_enc - total - credit_annuel) / 12
        moy = sum(impots) / len(impots)
        net_annuel = loyers_enc - total
        return Regime(
            nom=nom,
            charges_annuelles=charges,
            impot_annee1=impots[0],
            impot_moyen=moy,
            cf_avant_impot_mensuel=cf_avant,
            cf_apres_impot_mensuel=cf_avant - moy / 12,
            rendement_net=net_annuel / f.cout_total,
            rendement_net_net=(net_annuel - moy) / f.cout_total,
        )

    regimes: dict[str, Regime] = {}
    if bien.meuble:
        recettes = loyers_enc + charges_recuperees_encaissees
        ps = h.ps_lmnp
        if recettes <= h.micro_bic_plafond:
            imp = fiscalite.impot_micro(recettes, h.micro_bic_abattement, h.tmi, ps)
            regimes[MICRO_BIC] = regime(MICRO_BIC, dict(communes), [imp] * horizon)
        ch_reel = dict(communes, comptable=h.comptable_annuel)
        deductibles = (copro + bien.taxe_fonciere_annuelle + h.pno_mensuelle * 12 + communes["entretien"]
                       + communes.get("cfe", 0.0) + communes.get("gestion_agence", 0.0)
                       + h.comptable_annuel + assurance_annuelle)
        r = fiscalite.impot_lmnp_reel(recettes, deductibles, interets,
                                      _amortissements(bien, f, h, horizon), h.tmi, ps)
        regimes[LMNP_REEL] = regime(LMNP_REEL, ch_reel, r.impots_par_annee)
    else:
        ps = h.ps_foncier
        if loyers_enc <= h.micro_foncier_plafond:
            imp = fiscalite.impot_micro(loyers_enc, h.micro_foncier_abattement, h.tmi, ps)
            regimes[MICRO_FONCIER] = regime(MICRO_FONCIER, dict(communes), [imp] * horizon)
        recettes = loyers_enc + charges_recuperees_encaissees
        deductibles = (copro + bien.taxe_fonciere_annuelle + h.pno_mensuelle * 12 + communes["entretien"]
                       + communes.get("gestion_agence", 0.0) + assurance_annuelle)
        r = fiscalite.impot_foncier_reel(recettes, deductibles, interets, h.tmi, ps)
        regimes[FONCIER_REEL] = regime(FONCIER_REEL, dict(communes), r.impots_par_annee)

    return Analyse(
        bien=bien,
        financement=f,
        loyers_theoriques=loyers_theo,
        loyers_encaisses=loyers_enc,
        rendement_brut=loyers_theo / bien.prix,
        regimes=regimes,
    )


def prix_max_cashflow_nul(bien: Bien, h: Hypotheses, tolerance: float = 10.0) -> float | None:
    """Prix d'achat maximal pour lequel le cash-flow après impôt (meilleur régime) est >= 0.

    Tout le reste (loyer, charges, travaux, mobilier) est inchangé. None si même à
    1 000 € le cash-flow reste négatif (le problème n'est pas le prix).
    """
    def cf(prix: float) -> float:
        return analyser(replace(bien, prix=prix), h).meilleur.cf_apres_impot_mensuel

    bas, haut = 1_000.0, max(bien.prix, 1_000.0)
    if cf(bas) < 0:
        return None
    while cf(haut) >= 0:
        haut *= 2
    while haut - bas > tolerance:
        milieu = (bas + haut) / 2
        if cf(milieu) >= 0:
            bas = milieu
        else:
            haut = milieu
    return bas
