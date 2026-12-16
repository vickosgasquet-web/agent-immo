// Moteur de calcul du tableau de bord : portage À L'IDENTIQUE de src/agent/calculs (cashflow, crédit, fiscalité).
// Vérifié par tests/test_calcul_js.py (mêmes résultats que Python sur de vraies annonces).
const CALCUL = (() => {
  const mensualite = (c, t, n) => c <= 0 ? 0 : t === 0 ? c / n : c * (t / 12) / (1 - Math.pow(1 + t / 12, -n));
  const interetsAnnuels = (c, t, n, annees) => {
    const m = mensualite(c, t, n), r = t / 12, out = [];
    let crd = c, i = 0;
    for (let mois = 1; mois <= n; mois++) {
      const it = crd * r; crd -= (m - it); i += it;
      if (mois % 12 === 0 || mois === n) { out.push(i); i = 0; }
    }
    while (out.length < annees) out.push(0);
    return out.slice(0, annees);
  };
  const impotReel = (recettes, ch, interets, amorts, tmi, ps, avecAmort) => {
    const imp = []; let report = 0, deficit = 0;
    interets.forEach((it, k) => {
      let res = recettes - ch - it;
      if (res < 0) { deficit += -res; res = 0; } else { const u = Math.min(res, deficit); deficit -= u; res -= u; }
      if (avecAmort) { const dispo = amorts[k] + report, u = Math.min(res, dispo); report = dispo - u; res -= u; }
      imp.push(res * (tmi + ps));
    });
    return imp;
  };
  function analyser(b, h) {
    const notaire = b.prix * h.frais_notaire_pct;
    const hors = b.prix + b.frais_agence + notaire + b.travaux + b.mobilier + h.frais_dossier;
    const apport = b.apport != null ? b.apport : Math.min(notaire + b.mobilier + b.travaux, h.apport_max_par_bien);
    const emprunt = Math.max(hors - apport, 0) / (1 - h.garantie_pct), garantie = emprunt * h.garantie_pct;
    const n = h.duree_annees * 12;
    const mens = mensualite(emprunt, h.taux_credit, n), ass = emprunt * h.taux_assurance / 12;
    const moisLoues = 12 - b.vacance_mois, loyersEnc = b.loyer_mensuel * moisLoues;
    const copro = b.charges_copro_annuelles, recup = copro * (1 - h.part_copro_non_recuperable);
    const recupEnc = recup * moisLoues / 12;
    const communes = {copro_non_recuperable: copro * h.part_copro_non_recuperable, copro_recuperable_pendant_vacance: recup * b.vacance_mois / 12,
      taxe_fonciere: b.taxe_fonciere_annuelle, pno: h.pno_mensuelle * 12, entretien: h.entretien_pct * loyersEnc};
    if (b.meuble) communes.cfe = h.cfe_annuelle;
    if (h.gestion_agence) communes.gestion_agence = h.gestion_agence_pct * loyersEnc;
    const creditAnnuel = (mens + ass) * 12, H = h.horizon_impot_ans;
    const interets = interetsAnnuels(emprunt, h.taux_credit, n, H), assAn = ass * 12;
    const somme = o => Object.values(o).reduce((s, v) => s + v, 0);
    const regime = (nom, charges, impots) => {
      const total = somme(charges), cfAvant = (loyersEnc - total - creditAnnuel) / 12;
      const moy = impots.reduce((s, v) => s + v, 0) / impots.length;
      return {nom, charges, total, impot_annee1: impots[0], impot_moyen: moy, cf_avant: cfAvant, cf_apres: cfAvant - moy / 12,
        rendement_net: (loyersEnc - total) / (hors + garantie), rendement_net_net: (loyersEnc - total - moy) / (hors + garantie)};
    };
    const regimes = [], gest = communes.gestion_agence || 0;
    if (b.meuble) {
      const recettes = loyersEnc + recupEnc, ps = h.ps_lmnp;
      if (recettes <= h.micro_bic_plafond) regimes.push(regime('micro_bic', {...communes}, Array(H).fill(recettes * (1 - h.micro_bic_abattement) * (h.tmi + ps))));
      const ded = copro + b.taxe_fonciere_annuelle + h.pno_mensuelle * 12 + communes.entretien + (communes.cfe || 0) + gest + h.comptable_annuel + assAn;
      const bati = (b.prix + b.frais_agence + notaire + garantie + h.frais_dossier) * h.part_bati, am = [];
      for (let a = 1; a <= H; a++) am.push((a <= h.duree_amort_bati ? bati / h.duree_amort_bati : 0) + (a <= h.duree_amort_travaux ? b.travaux / h.duree_amort_travaux : 0) + (a <= h.duree_amort_mobilier ? b.mobilier / h.duree_amort_mobilier : 0));
      regimes.push(regime('lmnp_reel', {...communes, comptable: h.comptable_annuel}, impotReel(recettes, ded, interets, am, h.tmi, ps, true)));
    } else {
      const ps = h.ps_foncier;
      if (loyersEnc <= h.micro_foncier_plafond) regimes.push(regime('micro_foncier', {...communes}, Array(H).fill(loyersEnc * (1 - h.micro_foncier_abattement) * (h.tmi + ps))));
      const ded = copro + b.taxe_fonciere_annuelle + h.pno_mensuelle * 12 + communes.entretien + gest + assAn;
      regimes.push(regime('foncier_reel', {...communes}, impotReel(loyersEnc + recupEnc, ded, interets, [], h.tmi, ps, false)));
    }
    const meilleur = regimes.reduce((x, y) => y.cf_apres > x.cf_apres ? y : x);
    return {notaire, garantie, cout_total: hors + garantie, apport, emprunt, mensualite: mens, assurance: ass, mensualite_totale: mens + ass,
      loyers_encaisses: loyersEnc, rendement_brut: b.loyer_mensuel * 12 / b.prix, regimes, meilleur};
  }
  function prixMax(b, h) {
    const cf = p => analyser({...b, prix: p}, h).meilleur.cf_apres;
    let bas = 1000, haut = Math.max(b.prix, 1000);
    if (cf(bas) < 0) return null;
    while (cf(haut) >= 0) haut *= 2;
    while (haut - bas > 10) { const m = (bas + haut) / 2; if (cf(m) >= 0) bas = m; else haut = m; }
    return bas;
  }
  return {analyser, prixMax, mensualite};
})();
if (typeof module !== 'undefined') module.exports = CALCUL;
