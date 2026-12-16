/**
 * Agent immo — Google Sheet mis à jour automatiquement.
 *
 * Lit dashboard/tableur.json dans le dépôt GitHub privé (régénéré à chaque veille, lundi et jeudi)
 * et réécrit l'onglet « Annonces ». La colonne « Mes notes » est conservée d'une mise à jour à l'autre.
 *
 * Installation (une seule fois) : voir google/LISEZMOI.md.
 *   1. Coller ce fichier dans Extensions → Apps Script.
 *   2. Paramètres du projet → Propriétés du script → GITHUB_TOKEN = la clé GitHub (lecture seule).
 *   3. Exécuter la fonction « installer » et accepter les autorisations.
 */

const DEPOT = 'vickosgasquet-web/agent-immo';
const BRANCHE = 'claude/optimistic-noether-qay5n6';
const FICHIER = 'dashboard/tableur.json';
const ONGLET = 'Annonces';
const ONGLET_INFO = 'Infos';

// [titre de colonne, clé JSON, format]
const COLONNES = [
  ['Section', 'section'], ['★', 'favori', 'bool'], ['Nouvelle', 'nouvelle', 'bool'], ['Note /100', 'note', '0'],
  ['Ville', 'ville'], ['Quartier', 'quartier'], ['Titre', 'titre'], ['Pièces', 'pieces', '0'], ['Surface m²', 'surface', '0'],
  ['Prix affiché', 'prix', 'eur'], ['Prix max (CF ≥ 0)', 'prix_max_cf0', 'eur'], ['Remise nécessaire', 'remise', 'pct'],
  ['Cash-flow €/mois', 'cashflow', 'eur'], ['Loyer retenu', 'loyer', 'eur'], ['Rendement brut', 'rendement_brut', 'pct'],
  ['Coût total', 'cout_total', 'eur'], ['Emprunt', 'emprunt', 'eur'], ['Mensualité', 'mensualite', 'eur'],
  ['DPE', 'dpe'], ['Écart DVF', 'ecart_dvf', 'pct'], ['Déjà loué', 'loue', 'bool'], ['Badges', 'badges'],
  ['Raison', 'raison'], ['Vue le', 'vue_le'], ['Retirée le', 'retiree_le'], ['Annonce', 'url', 'lien'], ['id', 'id'],
];
const COL_NOTES = 'Mes notes';

function onOpen() {
  SpreadsheetApp.getUi().createMenu('Agent immo')
    .addItem('Mettre à jour maintenant', 'mettreAJour')
    .addToUi();
}

/** À lancer une fois : première mise à jour + mise à jour automatique chaque jour vers 10 h. */
function installer() {
  ScriptApp.getProjectTriggers()
    .filter(t => t.getHandlerFunction() === 'mettreAJour')
    .forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('mettreAJour').timeBased().everyDays(1).atHour(10).inTimezone('Europe/Paris').create();
  mettreAJour();
}

function lire_() {
  const token = PropertiesService.getScriptProperties().getProperty('GITHUB_TOKEN');
  if (!token) throw new Error('Clé GitHub absente : Paramètres du projet → Propriétés du script → GITHUB_TOKEN.');
  const url = `https://api.github.com/repos/${DEPOT}/contents/${FICHIER}?ref=${encodeURIComponent(BRANCHE)}`;
  const rep = UrlFetchApp.fetch(url, {
    headers: {Authorization: 'Bearer ' + token, Accept: 'application/vnd.github.raw+json', 'X-GitHub-Api-Version': '2022-11-28'},
    muteHttpExceptions: true,
  });
  const code = rep.getResponseCode();
  if (code === 401) throw new Error('Clé GitHub refusée ou expirée : en créer une nouvelle (voir LISEZMOI).');
  if (code !== 200) throw new Error(`GitHub a répondu ${code} : ${rep.getContentText().slice(0, 200)}`);
  return JSON.parse(rep.getContentText());
}

function mettreAJour() {
  const ss = SpreadsheetApp.getActive();
  const info = ss.getSheetByName(ONGLET_INFO) || ss.insertSheet(ONGLET_INFO);
  let data;
  try {
    data = lire_();
  } catch (e) {
    info.getRange('A4:B4').setValues([['Dernière erreur', `${new Date().toLocaleString('fr-FR')} — ${e.message}`]]);
    throw e;
  }
  const sh = ss.getSheetByName(ONGLET) || ss.insertSheet(ONGLET, 0);
  ['Feuille 1', 'Sheet1'].forEach(nom => { const f = ss.getSheetByName(nom); if (f && f.getLastRow() === 0) ss.deleteSheet(f); });

  // Conserver « Mes notes » (par id d'annonce).
  const notes = {};
  if (sh.getLastRow() > 1) {
    const ancien = sh.getRange(1, 1, sh.getLastRow(), sh.getLastColumn()).getValues();
    const iId = ancien[0].indexOf('id'), iN = ancien[0].indexOf(COL_NOTES);
    if (iId >= 0 && iN >= 0) ancien.slice(1).forEach(l => { if (l[iN] !== '') notes[l[iId]] = l[iN]; });
  }

  const entetes = [COL_NOTES, ...COLONNES.map(c => c[0])];
  const lignes = data.annonces.map(a => [notes[a.id] || '', ...COLONNES.map(([, k, f]) => {
    const v = a[k];
    if (v === null || v === undefined) return '';
    if (f === 'bool') return v ? 'oui' : '';
    if (f === 'lien') return `=HYPERLINK("${String(v).replace(/"/g, '""')}","Voir")`;
    return v;
  })]);

  sh.clear();
  sh.getRange(1, 1, 1, entetes.length).setValues([entetes]).setFontWeight('bold').setBackground('#1f1f1f').setFontColor('#ffffff');
  if (lignes.length) sh.getRange(2, 1, lignes.length, entetes.length).setValues(lignes);
  sh.setFrozenRows(1);
  sh.setFrozenColumns(1);

  const n = Math.max(lignes.length, 1);
  COLONNES.forEach(([, , f], i) => {
    const r = sh.getRange(2, i + 2, n, 1);
    if (f === 'eur') r.setNumberFormat('#,##0 €');
    else if (f === 'pct') r.setNumberFormat('0.0%');
    else if (f === '0') r.setNumberFormat('0');
  });

  // Couleurs : cash-flow et sections.
  const iCf = COLONNES.findIndex(c => c[1] === 'cashflow') + 2, iSec = 2;
  const cf = sh.getRange(2, iCf, n, 1);
  const sec = sh.getRange(2, iSec, n, 1);
  sh.setConditionalFormatRules([
    SpreadsheetApp.newConditionalFormatRule().whenNumberGreaterThanOrEqualTo(0).setFontColor('#137333').setBold(true).setRanges([cf]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenNumberLessThan(-50).setFontColor('#c5221f').setRanges([cf]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo('À visiter').setBackground('#ceead6').setRanges([sec]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo('À surveiller').setBackground('#fef7cd').setRanges([sec]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo('Opportunités à creuser').setBackground('#fde2d4').setRanges([sec]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo('Retirée').setFontColor('#9aa0a6').setRanges([sec]).build(),
  ]);
  if (sh.getFilter()) sh.getFilter().remove();
  sh.getRange(1, 1, lignes.length + 1, entetes.length).createFilter();
  sh.setColumnWidth(1, 220);
  sh.autoResizeColumns(2, entetes.length - 1);
  const iRaison = COLONNES.findIndex(c => c[1] === 'raison') + 2;
  sh.setColumnWidth(iRaison, 420);
  sh.getRange(2, iRaison, n, 1).setWrap(true);

  info.clear();
  info.getRange('A1:B3').setValues([
    ['Annonces mises à jour par l’agent le', data.mis_a_jour],
    ['Sheet rafraîchi le', new Date().toLocaleString('fr-FR')],
    ['Nombre d’annonces', lignes.length],
  ]);
  info.getRange('A6').setValue('Chiffres calculés par les scripts de l’agent (crédit 3,90 % / 25 ans, apport ≤ 20 k€, ' +
    'impôt moyen sur 10 ans). « Mes notes » est conservée à chaque mise à jour ; les autres colonnes sont réécrites.');
  info.autoResizeColumns(1, 2);
}
