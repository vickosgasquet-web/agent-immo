# Le tableau de bord en page web Google (pour partager sans compte Claude)

Même page que le tableau de bord Claude (vignettes, photos, fiche au clic, calculateur), à une adresse web
Google. Elle lit à chaque ouverture la dernière version produite par la veille (lundi et jeudi matin) :
**elle est toujours à jour, sans rien faire**. Seule différence : pas de favoris ★ (ils vivent sur claude.ai).

À faire **une seule fois, sur votre compte Gmail perso** (environ 10 minutes).

## 1. Créer la clé GitHub (lecture seule)

1. github.com → photo de profil → **Settings** → **Developer settings** → **Personal access tokens** →
   **Fine-grained tokens** → **Generate new token**.
2. **Token name** : `Page Google agent-immo` · **Expiration** : 1 an (ou la plus longue proposée).
3. **Repository access** : **Only select repositories** → `agent-immo`.
4. **Permissions** → **Repository permissions** → **Contents** : **Read-only** (rien d'autre).
5. **Generate token** et copier la clé (`github_pat_…`) : elle ne s'affiche qu'une fois.

## 2. Créer le script

1. Connecté à votre Gmail perso, ouvrir https://script.google.com → **Nouveau projet**.
   Renommer le projet (en haut à gauche) : « Annonces immo ».
2. Effacer le contenu de `Code.gs`, coller tout le fichier `google/page/Code.gs` du dépôt, enregistrer (💾).
3. ⚙️ **Paramètres du projet** → en bas **Propriétés du script** → **Ajouter une propriété** :
   `GITHUB_TOKEN` = la clé de l'étape 1 → **Enregistrer les propriétés du script**.
4. Revenir à l'éditeur (`< >`), choisir la fonction **tester** → **Exécuter**. Google demande l'autorisation :
   votre compte → « Google n'a pas validé cette application » → **Paramètres avancés** → **Accéder à Annonces immo
   (non sécurisé)** → **Autoriser** (normal pour un script personnel : il ne fait qu'appeler GitHub).
   Le journal doit afficher « OK : page de … Ko lue sur GitHub ».

## 3. Déployer

1. **Déployer** → **Nouveau déploiement** → roue ⚙️ → **Application web**.
2. **Exécuter en tant que** : **Moi**. **Qui a accès** : **Tout le monde** (votre père n'a pas besoin de compte Google).
3. **Déployer** → copier l'**URL de l'application web** (`https://script.google.com/macros/s/…/exec`).
4. Ouvrir l'URL pour vérifier, puis l'envoyer à votre père (il peut l'ajouter à l'écran d'accueil de son téléphone).

Il n'y a **rien à redéployer** quand les annonces changent : la page relit GitHub à chaque ouverture.
Seule une modification du script lui-même demande **Déployer → Gérer les déploiements → ✏️ → Nouvelle version**.

## Favoris ★ et annonces masquées 🗑

Chaque vignette (et chaque fiche) a deux boutons : ★ met l'annonce en favori, 🗑 la masque — elle disparaît
de toutes les listes et ne reste visible que dans l'onglet « 🗑 Masquées » (↩ pour la remettre).
La sélection est gardée par le script (Propriétés du script, clés `fav:…` et `masq:…`) : elle est **la même
pour tous ceux qui ouvrent la page** (toi et ton père). L'agent la recopie dans le dépôt à chaque veille
(`python -m agent selection` → `data/favoris.txt`, `data/masquees.txt`).

**Mettre à jour le script** (à faire une fois quand `Code.gs` change, l'adresse ne change pas) :
1. script.google.com → le projet → remplacer tout le contenu de `Code.gs` par la nouvelle version → 💾.
2. **Déployer → Gérer les déploiements** → ✏️ (modifier) → Version : **Nouvelle version** → **Déployer**.

## « Impossible d'ouvrir le fichier » (Google Drive)

- Adresse d'un déploiement **archivé** : n'utiliser que l'URL du déploiement **Actif** (Gérer les déploiements).
- Navigateur connecté à **plusieurs comptes Google** (ex. pro + perso) : défaut connu de Google, la page marche
  pourtant (vérifié le 2026-12-16 en navigation privée et en 4G). Ouvrir la page dans un **profil Chrome séparé**
  (perso seul ou sans compte) ou en navigation privée. Les visiteurs sans ces comptes ne sont pas concernés.

## Si ça s'arrête

La page affiche « Page momentanément indisponible » avec la raison.
- « Clé GitHub refusée ou expirée » : refaire l'étape 1 et remplacer `GITHUB_TOKEN` (étape 2.3).
- Pour couper l'accès : **Déployer → Gérer les déploiements → Archiver**, ou révoquer la clé sur GitHub.

## Sécurité

- La clé reste dans le script, côté Google : les visiteurs de la page ne la voient jamais.
- Elle ne permet que de **lire** le dépôt (y compris `config/profil.yaml` : revenus, apport) : ne partagez pas
  le **projet Apps Script** lui-même, seulement l'URL de la page.
- La page ne contient ni votre salaire ni vos crédits (retirés le 2026-12-16, vérifié par un test). Elle contient
  les annonces, leur analyse et les hypothèses de calcul (taux, apport max 20 k€). Toute personne ayant l'URL
  peut la voir : ne l'envoyez qu'à qui vous voulez.
