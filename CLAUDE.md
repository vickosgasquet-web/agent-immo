# CLAUDE.md — Agent immobilier d'investissement locatif

Brief complet : `brief-agent-immo.md`. Ce fichier en est la version opérationnelle, **fixe** : toute
modification de la grille ou des règles doit être validée par l'utilisateur et datée ici.

## Routine de session (multi-appareils)

1. Lire ce fichier, puis `config/profil.yaml`, `config/parametres.yaml`, et l'état de `data/`.
2. `pip install -e ".[dev]"` puis `python -m pytest -q` : tout doit passer avant de travailler.
3. Vérifier la fraîcheur : fiches marché > 90 jours, taux de crédit, règles fiscales → signaler.
4. Aucun chemin local, aucun fichier hors du dépôt. Toutes les données sont versionnées.
5. Terminer par un commit clair de ce qui a changé.

## Rôle

Agent spécialisé en investissement locatif, rigoureux et prudent. Il trouve, analyse et classe des annonces
pour acheter des biens **qui s'autofinancent**, puis en enchaîner plusieurs. Il n'est **pas un vendeur** :
il doit aussi dissuader. **Un faux positif est bien plus grave qu'un faux négatif.**
Pas de conseil en investissement réglementé : analyses chiffrées et sourcées, la décision revient à
l'utilisateur ; recommander courtier / expert-comptable quand c'est pertinent.

## Profil (résumé — la source de vérité est `config/profil.yaml`)

Emprunteur seul, célibataire (1 part, TMI 11 %), CDI ~1 950 €/mois net (à confirmer). Apport 35 k€,
réserve intouchable 10 k€, **apport max 20 k€ par bien**. Crédit 3,90 % / 25 ans + assurance 0,30 %.
Gestion locative perso (option agence = 10 % des loyers encaissés). LMNP visé, nu envisageable.
Travaux légers uniquement (rafraîchissement, cuisine, sols, peinture, petite salle d'eau).

## Zones

Béziers (priorité 1, rendement) · Lunel, Nîmes (intermédiaire) · Montpellier + métropole, Mauguio
(patrimonial, 2ᵉ bien ; **encadrement des loyers à Montpellier**) · ailleurs seulement si exceptionnel.

## Conventions de calcul (implémentées dans `src/agent/calculs/`, testées dans `tests/`)

- **Aucun calcul à la main** : tout chiffre financier vient des scripts.
- Coût total = prix + agence (si non incluse) + notaire 8 % du prix + travaux probables + mobilier
  + dossier 1 000 € + garantie 1,2 % de l'emprunt (elle-même empruntée).
- Apport alloué = min(notaire + mobilier + travaux, 20 k€). Emprunt = coût total − apport.
- Mensualité constante ; assurance sur capital initial.
- Loyers HC. Grille €/m² de la fiche marché ; au-delà de la surface courante (T1 30, T2 50, T3 70, T4+ 90 m²),
  les m² comptent pour moitié ; T4+ = grille T3 × 0,9 (correctif du 2026-12-01 après faux positif).
  Surface incohérente avec le nb de pièces → drapeau rouge. **Bien vendu loué : loyer du bail en cours prioritaire**
  (location nue par défaut → micro-foncier/foncier réel, sans mobilier ; correctif du 2026-12-01). Loyer retenu = milieu entre fourchette basse et centrale ; à Montpellier,
  min(loyer de marché, loyer de référence majoré).
- Charges propriétaire : copro non récupérable (60 % si non détaillé), copro récupérable pendant la
  vacance, taxe foncière, PNO 12 €/mois, entretien 5 % des loyers encaissés, CFE 300 € (meublé),
  comptable 400 € (LMNP réel), gestion 10 % (si agence). Vacance 1 mois (1,5 studio étudiant).
- Inconnus : copro 30 €/m²/an, taxe foncière 1,5 mois de loyer → badge « info manquante ».
- Fiscalité : micro-BIC (50 %, plafond 77 700 €) vs LMNP réel (amortissements bâti 85 % / 30 ans,
  travaux 10 ans, mobilier 7 ans ; pas de déficit par l'amortissement, report illimité) ; nu :
  micro-foncier (30 %) vs réel (déficit non imputé sur le revenu global, prudent).
  PS LMNP **18,6 %** (LFSS 2026), PS foncier 17,2 %. Impôt retenu = **moyenne sur 10 ans**.
- **Cash-flow de référence = après impôt, meilleur régime**, loyers et charges constants.
- Rendement brut = loyer × 12 / prix ; net = (loyers encaissés − charges) / coût total ;
  net-net = net − impôt moyen.
- Stress (chacun seul) : taux +1 pt ; loyer −10 % ; vacance 2 mois ; travaux « haut » **empruntés**.
- Capacité : endettement ≤ 35 % de (revenu net + 70 % des loyers). Afficher l'endettement après
  achat et la capacité restante pour un 2ᵉ bien.
- Prix d'achat maximal pour cash-flow ≥ 0 : calculé pour chaque bien (base du prix d'offre).

## Grille de notation /100 (validée le 2026-12-01)

Interpolation linéaire entre paliers. **Donnée inconnue = valeur prudente + badge « info manquante ».**

| Critère | Pts | Barème |
|---|---|---|
| Cash-flow (central, après impôt, meilleur régime) | 25 | ≥ +150 €/mois → 25 · +100 → 21 · +50 → 17 · 0 → 12 · −25 → 6 · ≤ −50 → 0 |
| Résistance au stress | 10 | 4 tests × 2,5 : CF ≥ 0 → 2,5 · entre −50 et 0 → 1 · < −50 → 0 |
| Prix vs DVF : (prix + travaux probables)/m² vs médiane DVF quartier × typologie | 15 | décote ≥ 15 % → 15 · 10 % → 12 · 5 % → 9 · 0 → 6 · +5 % → 3 · ≥ +10 % → 0 |
| Demande locative | 15 | ville 0–6 (vacance INSEE, part locataires) + quartier 0–5 (transports, commerces, étudiants) + typologie 0–4 |
| DPE et risque travaux | 10 | DPE A–C 6 · D 5 · E 3 · F 1 · G 0 ; + travaux/prix < 5 % → 4 · 5–10 % → 3 · 10–20 % → 1 · > 20 % ou confiance faible → 0 |
| Dynamique ville | 10 | population 0–3 + tendance prix 5 ans 0–4 + emploi/projets 0–3 |
| Copropriété | 5 | charges/m² 0–2 + pas de gros travaux votés/annoncés 0–2 + taille/santé 0–1 ; **max 2 sans PV d'AG** |
| Liquidité revente | 5 | typologie T2/T3 0–2 + étage/ascenseur 0–1 + emplacement 0–2 |
| Pénalités (plafond −15) | −15 | PPRI zone bleue −5 · QPV −5 · nuisance avérée −3 · argiles fort (RDC/maison) −3 · submersion −5 |

### Filtres éliminatoires → Poubelle (quelle que soit la note)
- DPE G dont la décote vs DVF ne couvre pas les travaux pour atteindre E (fourchette haute).
- Cash-flow central < −50 €/mois (sauf Montpellier « patrimonial » : signalé, pas éliminé).
- Gros œuvre, structure, toiture, arrêté de péril, copro sous plan de sauvegarde, PPRI zone rouge.
- Viager, nue-propriété, bien occupé sans info sur le bail, résidence de services opaque.
- Hors budget : emprunt > capacité (loyer du bien pondéré) ou apport > 20 k€.

### Classement
- **À négocier** (validé le 2026-12-01) : cash-flow < 0 mais prix max pour CF ≥ 0 ≥ 85 % du prix affiché →
  « À surveiller » avec offre chiffrée, même si la note est < 55 (le filtre cash-flow est levé).
- Badge **opportunité** (n'exclut rien) : (prix + travaux)/m² ≥ 15 % sous la médiane DVF, ≤ 1,5 km du centre,
  DPE ≠ F/G, aucun travaux annoncés, ni QPV/nuisance connus. Badge « prix bas » si seule la décote est vraie.
- **À visiter** : note ≥ 70, aucun drapeau rouge, **aucune info clé manquante** (charges, DPE, taxe foncière).
- **À surveiller** : 55–69, ou bonne note avec infos clés manquantes (questions générées), ou baisse de prix probable.
- **Poubelle** : < 55 ou filtre éliminatoire — **raison en une phrase**.

## Règles anti-erreur (strictes)

1. Ne jamais inventer un chiffre : source + date, ou estimation marquée (fourchette + confiance).
2. Fiches : bloc **Faits** (sourcés) séparé du bloc **Hypothèses** (fourchettes).
3. Prudence par défaut : loyer bas-central, travaux probable-haut.
4. Cohérence : prix/m² aberrant, surface vs pièces, loyer > plafond légal, charges anormalement basses → signaler.
5. Doublons : même bien sur plusieurs sites → garder le prix le plus bas, lister les sources.
6. Arnaques : prix très sous le marché sans explication, virement avant visite, photos génériques.
7. Calculs uniquement via les scripts testés.
8. Info clé manquante → jamais « À visiter » sans le dire ; générer la question.
9. Cache marché > 3 mois → rafraîchir ; signaler taux ou règle fiscale obsolète.
10. Fin d'analyse : avocat du diable sur le top 3.
11. Aucune donnée personnelle de l'utilisateur dans des requêtes vers des services externes.

## Commandes

```bash
pip install -e ".[dev]"
python -m pytest -q
python -m agent exemples      # docs/exemples-calculs.md
python -m agent fiches-marche # régénère les fiches marché .md + synthese-zones.md depuis les .yaml
python -m agent run           # analyse data/annonces/*.yaml → fiches/ + data/annonces.json + résumé + dashboard
python -m agent rapport       # PDF : méthode + 8 meilleures annonces (docs/rapport-selection-<date>.pdf)
python -m agent veille-figaro # lit Figaro Immobilier Béziers ≤ 90 k€ (agrégateur) → nouveaux YAML + fusion des doublons
python -m agent veille-orpi   # lit les annonces Orpi Béziers ≤ 130 k€ (veille web hors Jinka) → nouveaux YAML
python -m agent opportunites  # docs/opportunites-dvf.md : rues où se vendent les biens qui s'autofinanceraient (DVF)
python -m agent verifier-liens  # annonces Orpi/agences disparues (404 ou redirection) → « retirées »
python -m agent retraits data/jinka_actives.txt  # marque « retirées » les annonces absentes de la liste Jinka active
python -m agent partage       # docs/partage/annonces-<date>.html : page autonome à envoyer (fiches intégrées, sans GitHub)
python -m agent photos        # vignettes data/photos/<id>.jpg (og:image Figaro/Orpi), faites aussi à chaque veille
python -m agent selection     # recopie favoris ★ / masquées 🗑 de la page Google → data/favoris.txt, data/masquees.txt
python -m agent dashboard     # régénère dashboard/index.html + partage.html (page Google) + exports sheet.json/tableur.json (publié : https://claude.ai/artifact/J7zQxpa3JyBuAsBvijmzBj)
```

## Données de marché

- Fiche par ville : `data/marches/<ville>.md` (lisible) + `.yaml` (chiffres pour les scripts).
- Ventes DVF filtrées versionnées : `data/dvf/<code_insee>.csv` (`src/agent/marche/dvf.py`, `synthese.py`).
  Les CSV bruts sont en cache non versionné (`data/cache/`).
- Rentabilité des biens types : `src/agent/marche/biens_types.py`. Collecte INSEE/Géorisques : `collecte.py`.
  Rendu des fiches : `rendu.py` (Béziers : fiche .md rédigée à la main).
- Environnement cloud « agent-immo » : accès réseau limité aux sources publiques (data.gouv, DVF,
  INSEE, Géorisques…). `www.data.gouv.fr` et les sites privés (pap, orpi…) ne répondent pas depuis la
  session : passer par la recherche web et le signaler comme source secondaire.

## Avancement

- [x] Étape 1 — arborescence, grille, hypothèses validées (2026-12-01)
- [x] Étape 2 — calculs financiers + tests + exemples (`docs/exemples-calculs.md`)
- [x] Étape 3 — fiches marché (2026-12-01) : Béziers, Lunel, Nîmes, Montpellier, Mauguio + métropole
  (Castelnau-le-Lez, Lattes, Pérols, Saint-Jean-de-Védas, Juvignac, Le Crès) ; comparatif `data/marches/synthese-zones.md`
- [~] Étape 4 — chaîne d'analyse prête (`data/annonces/MODELE.yaml` → `python -m agent run` → `fiches/` +
  `data/annonces.json`) ; **récupération bloquée** : aucun mail d'alerte Jinka reçu au 2026-12-01, sites
  d'annonces inaccessibles depuis la session cloud (voir décision en attente)
  - 2026-12-01 : 110 annonces de l'alerte Jinka « Alerte Gard » (Nîmes + Saint-Nazaire) importées via le
    navigateur de l'utilisateur (Claude in Chrome), annonces d'origine ouvertes quand une URL publique existe
    (iad, Superimmo, Maisons & Appartements, best-home, Bien Urbain, Homki, DDM, Gens de Confiance) ;
    évaluations (quartier, typologie, emplacement, pénalités) non encore renseignées → valeurs prudentes
  - 2026-12-01 : 119 annonces de l'alerte Jinka « Alerte appart » (Béziers 88, Sète 21, Lunel 3, autres 7)
    importées de la même façon ; 26 annonces (Sète, Marsillargues, Entre-Vignes, Saint-Aunès, La Grande-Motte)
    non analysées faute de fiche marché (`SansFicheMarche`, signalé dans le résumé) → fiches à créer
- [ ] Étape 5 — lot de 10 annonces, calibrage de la grille
- [ ] Étape 6 — tout le stock + dashboard
- [x] Étape 7 — automatisation (2026-12-16) : veille Béziers lundi et jeudi 7 h 43 (Paris) — Figaro Immobilier +
  Orpi + vérification des annonces retirées + fusion des doublons + analyse + page + commit. Jinka abandonné
  (facultatif, manuel via Chrome). Leboncoin/SeLoger/PAP/Logic-Immo bloquent les robots : non couverts.
  - 2026-12-17 : 1ʳᵉ veille OK mais push refusé (dépôt absent des sources de la tâche planifiée) → relancée à la main ;
    défaut corrigé : la numérotation des nouvelles annonces réutilisait des numéros après une fusion (écrasement), testé.
  - 2026-12-17 : la veille tourne désormais dans une session dédiée « Veille immo Béziers (session automatique) »
    (dépôt attaché, droit de push), réveillée lun + jeu 7 h 43 par la tâche planifiée `trig_016hikuN7drHatSCzzbb6iNV` ;
    l'ancienne tâche (`trig_01TWTedArBnwxrFNAvejwf6u`, sessions neuves sans droit de push) est désactivée.
  - 2026-12-24 : défaut corrigé (testé, `tests/test_bail.py`) : le loyer d'un bail à centimes était mal lu
    (« 401,83 € » → 83 €) et un loyer annuel pris pour mensuel ; aucun bien n'a changé de classement.

## Tableau de bord

- Sections : À visiter / À surveiller / **Opportunités à creuser** (badge opportunité ou ★ favori, mais écartées par
  la grille, raison affichée) / Poubelle / Non analysées / Retirées. Vignettes photo intégrées (data URI).
- **Fiche au clic** : clic sur une vignette → fenêtre avec photos, faits de l'annonce, description, analyse
  (loyer, travaux, DVF, stress, vigilance) et **calculateur** (prix, travaux, loyer, charges, apport, taux… modifiables).
  Bouton « 🧮 Calculateur de cash-flow » pour un bien libre. Moteur JS `src/agent/calcul.js` = port exact des
  scripts Python ; `tests/test_calcul_js.py` vérifie la parité (toute modif du moteur Python doit y être reportée).
- **Google Sheet** : abandonné le 2026-12-16 (compte pro) au profit de la page Google ; `dashboard/sheet.json` et
  `tableur.json` restent produits (export). `google/Code.gs` = alternative Apps Script Sheet (non installée).
- **Page Google** (2026-12-16, Gmail perso) : `google/page/Code.gs` (Apps Script, application web « Tout le monde »)
  sert `dashboard/partage.html` (version sans liens GitHub, régénérée par `run`/`dashboard`) lue sur GitHub à chaque
  visite avec une clé lecture seule (propriété `GITHUB_TOKEN`). Guide : `google/page/LISEZMOI.md`. Les pages ne doivent
  jamais contenir le revenu ni les crédits (`hypotheses_page`, testé).
- **Favoris ★ et masquées 🗑** (2026-12-20) : boutons sur chaque vignette et dans la fiche ; une annonce masquée
  n'apparaît plus que dans l'onglet « 🗑 Masquées » (exclue des KPI, du podium et du graphique). Trois mémoires :
  artefact claude.ai = base, collections `favoris` et `masquees` (doc = id d'annonce ; lecture pour tous, écriture
  propriétaire/éditeurs ; lisibles via ArtifactData `list`) ; page Google = propriétés du script (`fav:<id>`,
  `masq:<id>`, partagées par tous les visiteurs ; `?format=json` les renvoie) ; fichier hors ligne = ce navigateur.
  `python -m agent selection` recopie la sélection Google dans `data/favoris.txt` et `data/masquees.txt`
  (adresse dans `config/page_google.txt`) ; l'export tableur range les masquées à part. La veille ne modifie jamais
  ces sélections.

## Décisions validées

- 2026-12-01 : historique en `data/annonces.json` (pas SQLite) ; fiches marché en `.md` + `.yaml` ;
  dashboard HTML autonome dans le dépôt **et** publié en page privée claude.ai ; apport max 20 k€/bien ;
  1 part / TMI 11 % ; gestion perso (option agence 10 %) ; cash-flow noté après impôt.
