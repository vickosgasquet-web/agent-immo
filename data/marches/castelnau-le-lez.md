# Fiche marché — Castelnau-le-Lez (34057)

> Rôle : **métropole de Montpellier — patrimonial** · Fiche du **2026-12-01** · À rafraîchir après le **2027-03-01**
> Données : `data/marches/castelnau-le-lez.yaml` · Ventes DVF filtrées : `data/dvf/34057.csv`

## En bref

1. Commune de la **métropole de Montpellier**, hors encadrement des loyers (dispositif limité à Montpellier).
2. Voir la synthèse comparative `data/marches/synthese-zones.md` : **aucun autofinancement possible** au prix du marché (décote nécessaire > 59 %).

---

## 1. FAITS (sourcés)

### 1.1 Prix de vente réels — DVF (appartements anciens)

Source : DVF géolocalisées (Etalab/DGFiP), files.data.gouv.fr/geo-dvf/latest, commune 34057 (généré le 2026-12-01). Filtre : ventes d'un seul appartement ancien (hors VEFA), 9–200 m², 300–10 000 €/m², dépendances tolérées.

| Année | Ventes | Médiane €/m² | Q1 – Q3 €/m² | Prix médian |
|---|---:|---:|---|---:|
| 2021 | 288 | 3 579 | 2 944 – 4 152 | 176 000 € |
| 2022 | 333 | 3 821 | 3 304 – 4 317 | 179 970 € |
| 2023 | 302 | 3 864 | 3 335 – 4 415 | 180 000 € |
| 2024 | 221 | 3 789 | 3 333 – 4 309 | 172 839 € |
| 2025 | 289 | 3 855 | 3 361 – 4 342 | 184 200 € |

Évolution de la médiane : **+1,7 %** sur 1 an · **+0,9 %** sur 3 ans · **+7,7 %** sur 4 ans

**Par typologie (2024–2025)**

| Typo | Ventes | Médiane €/m² | Q1 – Q3 | Prix médian | Surface médiane |
|---|---:|---:|---|---:|---:|
| T1 | 89 | 4 140 | 3 571 – 4 650 | 103 690 € | 26 m² |
| T2 | 188 | 3 946 | 3 600 – 4 289 | 163 550 € | 42 m² |
| T3 | 150 | 3 794 | 3 265 – 4 331 | 235 000 € | 62 m² |
| T4+ | 83 | 3 044 | 2 737 – 3 748 | 247 730 € | 80 m² |

### 1.2 Loyers et encadrement

- Pas de source spécifique : hypothèses dérivées de Montpellier (légèrement inférieures).
- Encadrement : **non concerné**.

### 1.3 Démographie, logement, emploi — INSEE

Source : INSEE, Dossier complet COM-34057 (https://www.insee.fr/fr/statistiques/2011101?geo=COM-34057), consulté le 2026-12-01.

| Indicateur | Valeur |
|---|---|
| Population | 16 664 (2012) → 20 480 (2017) → 26 058 (2023) |
| Logements vacants | 5,8 % (2012) → 7 % (2017) → 5,1 % (2023) |
| Résidences principales louées | 51,7 % (dont HLM 10,9 %) ; ancienneté moyenne des locataires 4,2 ans |
| Petits logements (rés. principales) | 1 pièce 10,5 % · 2 pièces 24,5 % |
| Chômage 15–64 ans (recensement) | 13 % (2012) → 12,7 % (2017) → 10,4 % (2023) |
| Niveau de vie médian / taux de pauvreté | 28 200 € / 14,7 % |
| Étudiants (part des 15–64 ans) / scolarisés 18–24 ans | 10,8 % / 1 682 |

### 1.5 Fiscalité locale

- Taux communal de taxe foncière bâti voté à **51,95 % en 2025** (54,11 % en 2024), d'après la délibération municipale (via recherche web).
- Droits de mutation de l'Hérault à 5 % depuis avril/mai 2025, jusqu'au 31/03/2028 (legifiscal, Banque des Territoires) : hypothèse de frais à 8 % confirmée.

### 1.6 Risques — Géorisques

Source : API Géorisques (georisques.gouv.fr/api/v1), consultée le 2026-12-01.

- Risques recensés : Inondation, Mouvement de terrain, Séisme, Feu de forêt, Radon, Transport de marchandises dangereuses.
- Plans de prévention : PPRI_Lez_BasseVallee (PPRN-I, modifié le 22/01/2025), Castelnau-le-Lez (PPRN-I, modifié le 23/10/2025).
- Sismicité : 2 - FAIBLE · radon : classe 2.
- **21 arrêtés CatNat** : 1 tempête, 15 inondations et/ou coulées de boue, 5 sécheresse. Derniers : 19/12/2025 Inondations et/ou Coulées de Boue, 29/09/2026 Inondations et/ou Coulées de Boue.
- ➜ Zonage PPRI à vérifier **à l'adresse** de chaque annonce (zone rouge = éliminatoire, bleue = −5).

### 1.7 Quartiers prioritaires (QPV) — INSEE Flash Occitanie, déc. 2024 (contours au 01/01/2024)

- Aucun QPV recensé sur la commune (INSEE, 2024).

---

## 2. HYPOTHÈSES

**Loyers meublés HC retenus (€/m²/mois) — HYPOTHÈSE, confiance faible**

| Typo | Bas | Central | Haut | Retenu |
|---|---:|---:|---:|---:|
| T1 | 18 | 20 | 22 | 19 |
| T2 | 14 | 15 | 16,5 | 14,5 |
| T3 | 12 | 13,5 | 15 | 12,75 |

Méthode : aucune donnée officielle par typologie téléchargeable (CSV carte des loyers inaccessible depuis la session) ; fourchettes construites à partir des sources secondaires listées en 1.2, avec un loyer au m² plus élevé pour les petites surfaces. À remplacer par 3 comparables meublés récents par typologie.

Autres : copro inconnue 30 €/m²/an, taxe foncière 1,5 mois de loyer, sans travaux, mobilier par défaut, vacance 1 mois (1,5 pour T1).

---

## 3. LECTURE — autofinancement possible ?

Calculs : `src/agent/marche/biens_types.py` (scripts testés). Profil : 3,90 % / 25 ans, apport ≤ 20 k€, TMI 11 %.

| Bien type | Prix | Loyer | Rdt brut | **Cash-flow après impôt** | Prix max CF ≥ 0 | Décote nécessaire | Capacité |
|---|---:|---:|---:|---:|---:|---:|:---:|
| T1 commune (médiane DVF), 26 m² | 107 640 € | 494 € | 5,5 % | **-366 €** | 41 654 € | -61,3 % | ✅ |
| T2 commune (médiane DVF), 42 m² | 165 732 € | 609 € | 4,4 % | **-606 €** | 56 289 € | -66,0 % | ❌ hors budget |
| T2 commune (1er quartile DVF), 42 m² | 151 200 € | 609 € | 4,8 % | **-526 €** | 56 289 € | -62,8 % | ❌ hors budget |
| T3 commune (médiane DVF), 62 m² | 235 228 € | 790 € | 4,0 % | **-923 €** | 74 940 € | -68,1 % | ❌ hors budget |

### Ce que ça signifie
- Prix de 3 000 à 4 800 €/m² pour des loyers proches de Montpellier hors centre : rendement brut de 3,3 à 5,5 %. **Hors cible pour l'autofinancement.**

### Avocat du diable
- Les loyers sont des hypothèses dérivées : confiance très faible.

---

## 4. Préparation de la notation (scores ville, à valider au calibrage)
- Demande ville et dynamique : à calculer si une annonce exceptionnelle s'y présente.

## 5. Lacunes à combler
- [ ] Loyers réels.
- [ ] Taxe foncière.

## Sources
- [DVF géolocalisées — data.gouv.fr](https://files.data.gouv.fr/geo-dvf/latest/csv/)
- [INSEE — Dossier complet 34057](https://www.insee.fr/fr/statistiques/2011101?geo=COM-34057)
- [API Géorisques](https://georisques.gouv.fr/api/v1/gaspar/risques)
- [legifiscal — hausse DMTO 2025](https://www.legifiscal.fr/actualites-fiscales/4107-frais-notaire-hausse-05-point-votee-27-departements.html)
- [Castelnau-le-Lez — vote des taux](https://castelnau-le-lez.fr/app/uploads/2024/12/04-Vote-des-taux-tampon.pdf)
