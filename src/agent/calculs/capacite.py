"""Capacité d'emprunt et taux d'endettement (méthode HCSF, loyers pondérés).

Endettement = mensualités (assurance incluse) / (revenu net + pondération × loyers).
Hypothèse : la banque ajoute 70 % des loyers aux revenus (méthode variable selon les
banques — à confirmer avec un courtier).
"""
from __future__ import annotations

from agent.calculs.credit import mensualite_pour_un_euro
from agent.config import Hypotheses


def revenus_retenus(h: Hypotheses, loyers_supplementaires: float = 0.0) -> float:
    return h.revenu_net_mensuel + h.ponderation_loyers * (h.loyers_existants_mensuels + loyers_supplementaires)


def taux_endettement(h: Hypotheses, mensualite_nouvelle: float = 0.0, loyer_nouveau: float = 0.0) -> float:
    return (h.credits_en_cours_mensuels + mensualite_nouvelle) / revenus_retenus(h, loyer_nouveau)


def mensualite_max(h: Hypotheses, loyer_nouveau: float = 0.0) -> float:
    return max(h.taux_endettement_max * revenus_retenus(h, loyer_nouveau) - h.credits_en_cours_mensuels, 0.0)


def capacite_emprunt(h: Hypotheses, loyer_nouveau: float = 0.0) -> float:
    """Capital maximal empruntable, en comptant éventuellement le loyer du bien financé."""
    return mensualite_max(h, loyer_nouveau) / mensualite_pour_un_euro(h.taux_credit, h.duree_annees * 12,
                                                                      h.taux_assurance)


def apres_achat(h: Hypotheses, mensualite: float, loyer: float) -> Hypotheses:
    """Profil mis à jour après l'achat d'un bien (pour évaluer le bien suivant)."""
    return h.avec(credits_en_cours_mensuels=h.credits_en_cours_mensuels + mensualite,
                  loyers_existants_mensuels=h.loyers_existants_mensuels + loyer)
