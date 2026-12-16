# Google Sheet des annonces (mis à jour automatiquement)

> **Non utilisé** : le Sheet est rempli directement par la veille via le connecteur Google Sheets (voir CLAUDE.md). Ce script reste une alternative pour un compte Google non relié à Claude.

Le Sheet lit `dashboard/tableur.json`, que la veille régénère à chaque passage (lundi et jeudi matin).
Le script le relit **chaque jour vers 10 h**. Il ne faut rien faire après l'installation.

Ce qui est copié : une ligne par annonce, avec la section, la note, le prix, le prix max pour un cash-flow
≥ 0, la remise nécessaire, le cash-flow, le loyer, le rendement, le coût total, l'emprunt, la mensualité,
le DPE, les badges, la raison et le lien vers l'annonce. La colonne **Mes notes** (la première) est
conservée d'une mise à jour à l'autre : c'est la seule à remplir à la main. Les autres sont réécrites.

## Installation (une seule fois, environ 10 minutes)

### 1. Créer la clé GitHub (lecture seule)

1. Sur github.com : photo de profil → **Settings** → **Developer settings** → **Personal access tokens** →
   **Fine-grained tokens** → **Generate new token**.
2. **Token name** : `Google Sheet agent-immo`. **Expiration** : 1 an (ou la plus longue proposée).
3. **Repository access** : **Only select repositories** → `agent-immo`.
4. **Permissions** → **Repository permissions** → **Contents** : **Read-only**. Ne rien cocher d'autre.
5. **Generate token**, puis copier la clé (commence par `github_pat_`). Elle ne s'affiche qu'une fois.

### 2. Créer le Sheet et coller le script

1. Ouvrir https://sheets.new et le nommer, par exemple « Agent immo — annonces ».
2. Menu **Extensions** → **Apps Script**.
3. Effacer le contenu de `Code.gs` et coller tout le fichier `google/Code.gs` du dépôt. Enregistrer (💾).
4. À gauche, ⚙️ **Paramètres du projet** → tout en bas **Propriétés du script** → **Ajouter une propriété** :
   - Propriété : `GITHUB_TOKEN`
   - Valeur : la clé copiée à l'étape 1
   - **Enregistrer les propriétés du script**.

### 3. Lancer l'installation

1. Revenir dans l'éditeur (`< >` à gauche). En haut, choisir la fonction **installer**, puis **Exécuter**.
   Il n'y a **pas** besoin de « Déployer » : ce bouton sert aux applications web, pas ici.
2. Google demande l'autorisation : choisir votre compte → « Google n'a pas validé cette application » →
   **Paramètres avancés** → **Accéder à … (non sécurisé)** → **Autoriser**. C'est normal pour un script
   personnel : il demande seulement de modifier ce Sheet et d'appeler GitHub.
3. Revenir dans le Sheet : l'onglet **Annonces** est rempli, l'onglet **Infos** montre la date.
   Un menu **Agent immo → Mettre à jour maintenant** apparaît (après rechargement de la page).

### 4. Partager avec votre père

Bouton **Partager** → son adresse → **Lecteur** (pas Éditeur).
En lecture seule, il ne peut ni ouvrir le script ni voir la clé. S'il veut faire ses calculs, il fait
**Fichier → Créer une copie** : sa copie n'a pas le script et ne se met pas à jour.

## Si ça s'arrête

L'onglet **Infos** indique la date de la dernière mise à jour et, s'il y en a une, la dernière erreur.
- « Clé GitHub refusée ou expirée » : refaire l'étape 1, remplacer la valeur de `GITHUB_TOKEN` (étape 2.4).
- Pour arrêter complètement : Apps Script → ⏰ **Déclencheurs** → supprimer « mettreAJour ».

## Sécurité

La clé ne permet que de **lire** ce dépôt, rien d'autre. Elle donne toutefois accès à tout le dépôt, y compris
`config/profil.yaml` (revenus, apport). Ne pas donner le rôle Éditeur sur le Sheet à quelqu'un qui ne doit pas
voir ces informations. En cas de doute : GitHub → Fine-grained tokens → **Revoke** sur la clé.
