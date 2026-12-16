/**
 * Agent immo — le tableau de bord en page web Google (Apps Script, application web).
 *
 * À chaque visite, lit dashboard/partage.html dans le dépôt GitHub privé (régénéré par la veille du lundi
 * et du jeudi) et l'affiche : vignettes, photos, fiche au clic, calculateur. La page est donc toujours à jour,
 * sans déclencheur. Les favoris ★ (propres à claude.ai) sont masqués.
 *
 * La clé GitHub reste côté serveur (propriété du script GITHUB_TOKEN) : les visiteurs ne la voient jamais.
 * Installation : google/page/LISEZMOI.md.
 */

const DEPOT = 'vickosgasquet-web/agent-immo';
const BRANCHE = 'claude/optimistic-noether-qay5n6';
const FICHIER = 'dashboard/partage.html';

function doGet() {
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

function echapper_(s) {
  return String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
}

/** À lancer une fois depuis l'éditeur pour vérifier la clé (affiche la taille de la page dans le journal). */
function tester() {
  const html = lirePage_();
  console.log('OK : page de ' + Math.round(html.length / 1024) + ' Ko lue sur GitHub.');
}
