/**
 * Agent immo — le tableau de bord en page web Google (Apps Script, application web).
 *
 * À chaque visite, lit dashboard/partage.html dans le dépôt GitHub privé (régénéré par la veille du lundi
 * et du jeudi) et l'affiche : vignettes, photos, fiche au clic, calculateur. La page est donc toujours à jour,
 * sans déclencheur.
 *
 * Favoris ★ et annonces masquées 🗑 : enregistrés ici, dans les propriétés du script (une propriété par annonce,
 * « fav:<id> » ou « masq:<id> »), donc partagés par tous les visiteurs de la page. La page les lit et les modifie
 * par google.script.run (etatSelection, basculerSelection). `?format=json` renvoie la sélection (lue par l'agent).
 *
 * La clé GitHub reste côté serveur (propriété du script GITHUB_TOKEN) : les visiteurs ne la voient jamais.
 * Installation : google/page/LISEZMOI.md.
 */

const DEPOT = 'vickosgasquet-web/agent-immo';
const BRANCHE = 'claude/optimistic-noether-qay5n6';
const FICHIER = 'dashboard/partage.html';

function doGet(e) {
  if (e && e.parameter && e.parameter.format === 'json') {
    return ContentService.createTextOutput(JSON.stringify(etatSelection()))
      .setMimeType(ContentService.MimeType.JSON);
  }
  let html;
  try {
    html = lirePage_();
  } catch (e) {
    return HtmlService.createHtmlOutput(
      '<meta charset="utf-8"><div style="font:16px sans-serif;padding:24px;max-width:640px">' +
      '<h2>Page momentanément indisponible</h2><p>' + echapper_(e.message) + '</p></div>')
      .setTitle('Annonces immo');
  }
  // Les liens s'ouvrent dans un nouvel onglet (la page est affichée dans un cadre Google).
  html = html.replace(/<head>/i, '<head><base target="_blank">');
  return HtmlService.createHtmlOutput(html)
    .setTitle('Annonces immo — Béziers')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1');
}

function lirePage_() {
  const token = PropertiesService.getScriptProperties().getProperty('GITHUB_TOKEN');
  if (!token) throw new Error('Clé GitHub absente : Paramètres du projet → Propriétés du script → GITHUB_TOKEN.');
  const url = `https://api.github.com/repos/${DEPOT}/contents/${FICHIER}?ref=${encodeURIComponent(BRANCHE)}`;
  const rep = UrlFetchApp.fetch(url, {
    headers: {Authorization: 'Bearer ' + token, Accept: 'application/vnd.github.raw+json', 'X-GitHub-Api-Version': '2022-11-28'},
    muteHttpExceptions: true,
  });
  const code = rep.getResponseCode();
  if (code === 401) throw new Error('Clé GitHub refusée ou expirée : en créer une nouvelle (voir LISEZMOI).');
  if (code === 404) throw new Error('Fichier introuvable sur GitHub : vérifier le dépôt, la branche et les droits de la clé.');
  if (code !== 200) throw new Error('GitHub a répondu ' + code + '.');
  return rep.getContentText('UTF-8');
}

const TYPES_ = ['fav', 'masq'];
const ID_ = /^[A-Za-z0-9][A-Za-z0-9_-]{0,99}$/;
const MAX_ = 3000;

/** Sélection partagée : {fav: [ids], masq: [ids]}. Appelée par la page (google.script.run). */
function etatSelection() {
  const props = PropertiesService.getScriptProperties().getProperties();
  const r = {fav: [], masq: []};
  Object.keys(props).forEach(k => {
    const m = /^(fav|masq):(.+)$/.exec(k);
    if (m) r[m[1]].push(m[2]);
  });
  return r;
}

/** Ajoute (on = true) ou retire une annonce des favoris ('fav') ou des masquées ('masq'). */
function basculerSelection(type, id, on) {
  id = String(id);
  if (TYPES_.indexOf(type) < 0 || !ID_.test(id)) throw new Error('Demande invalide.');
  const props = PropertiesService.getScriptProperties();
  const cle = type + ':' + id;
  if (on) {
    if (Object.keys(props.getProperties()).length > MAX_) throw new Error('Trop d\'annonces enregistrées.');
    props.setProperty(cle, new Date().toISOString());
  } else {
    props.deleteProperty(cle);
  }
  return true;
}

function echapper_(s) {
  return String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
}

/** À lancer une fois depuis l'éditeur pour vérifier la clé (affiche la taille de la page dans le journal). */
function tester() {
  const html = lirePage_();
  console.log('OK : page de ' + Math.round(html.length / 1024) + ' Ko lue sur GitHub.');
}
