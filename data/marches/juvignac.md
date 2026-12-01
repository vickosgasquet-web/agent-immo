# Fiche marché — Juvignac (34123)

> Rôle : **métropole de Montpellier — patrimonial** · Fiche du **2026-12-01** · À rafraîchir après le **2027-03-01**
> Données : `data/marches/juvignac.yaml` · Ventes DVF filtrées : `data/dvf/34123.csv`

## En bref

1. Commune de la **métropole de Montpellier**, hors encadrement des loyers (dispositif limité à Montpellier).
2. Voir la synthèse comparative `data/marches/synthese-zones.md` : **aucun autofinancement possible** au prix du marché (décote nécessaire > 59 %).

---

## 1. FAITS (sourcés)

### 1.1 Prix de vente réels — DVF (appartements anciens)

Source : DVF géolocalisées (Etalab/DGFiP), files.data.gouv.fr/geo-dvf/latest, commune 34123 (généré le 2026-12-01). Filtre : ventes d'un seul appartement ancien (hors VEFA), 9–200 m², 300–10 000 €/m², dépendances tolérées.

| Année | Ventes | Médiane €/m² | Q1 – Q3 €/m² | Prix médian |
|---|---:|---:|---|---:|
| 2021 | 81 | 3 139 | 2 896 – 3 391 | 181 020 € |
| 2022 | 79 | 3 271 | 2 889 – 3 637 | 182 000 € |
| 2023 | 73 | 3 308 | 3 017 – 3 574 | 166 950 € |
| 2024 | 72 | 3 148 | 2 950 – 3 347 | 176 175 € |
| 2025 | 96 | 3 081 | 2 895 – 3 336 | 175 000 € |

Évolution de la médiane : **-2,1 %** sur 1 an · **-5,8 %** sur 3 ans · **-1,8 %** sur 4 ans

**Par typologie (2024–2025)**

| Typo | Ventes | Médiane €/m² | Q1 – Q3 | Prix médian | Surface médiane |
|---|---:|---:|---|---:|---:|
| T1 | 7 | 3 312 | 3 105 – 3 498 | 92 050 € | 29 m² |
| T2 | 59 | 3 205 | 3 040 – 3 500 | 138 000 € | 43 m² |
| T3 | 94 | 3 010 | 2 836 – 3 238 | 190 000 € | 62 m² |
| T4+ | 8 | 3 207 | 2 985 – 3 477 | 291 168 € | 84,5 m² |

### 1.2 Loyers et encadrement

- Pas de source spécifique : hypothèses dérivées de Montpellier (légèrement inférieures).
- Encadrement : **non concerné**.

### 1.3 Démographie, logement, emploi — INSEE

Source : INSEE, Dossier complet COM-34123 (https://www.insee.fr/fr/statistiques/2011101?geo=COM-34123), consulté le 2026-12-01.

| Indicateur | Valeur |
|---|---|
| Population | 7 865 (2012) → 11 084 (2017) → 14 055 (2023) |
| Logements vacants | 5,2 % (2012) → 6,8 % (2017) → 4,7 % (2023) |
| Résidences principales louées | 46,5 % (dont HLM 11,2 %) ; ancienneté moyenne des locataires 4,1 ans |
| Petits logements (rés. principales) | 1 pièce 5,3 % · 2 pièces 17 % |
| Chômage 15–64 ans (recensement) | 11,1 % (2012) → 13,5 % (2017) → 13,4 % (2023) |
| Niveau de vie médian / taux de pauvreté | 25 630 € / 18 % |
| Étudiants (part des 15–64 ans) / scolarisés 18–24 ans | 10,9 % / 686 |

### 1.5 Fiscalité locale

- Taux de taxe foncière : non recherché à ce stade.
- Droits de mutation de l'Hérault à 5 % depuis avril/mai 2025, jusqu'au 31/03/2028 (legifiscal, Banque des Territoires) : hypothèse de frais à 8 % confirmée.

### 1.6 Risques — Géorisques

Source : API Géorisques (georisques.gouv.fr/api/v1), consultée le 2026-12-01.

- Risques recensés : Inondation, Mouvement de terrain, Séisme, Feu de forêt, Radon, Transport de marchandises dangereuses.
- Plans de prévention : PPR_Multi_Mosson_Amont (PPRN-Multi, modifié le 18/08/2025), PPRN-IF - Juvignac (PPRN-IF, modifié le 18/12/2024).
- Sismicité : 2 - FAIBLE · radon : classe 1.
- **22 arrêtés CatNat** : 1 tempête, 11 inondations et/ou coulées de boue, 10 sécheresse. Derniers : 19/12/2025 Inondations et/ou Coulées de Boue, 29/09/2026 Inondations et/ou Coulées de Boue.
- ➜ Zonage PPRI à vérifier **à l'adresse** de chaque annonce (zone rouge = éliminatoire, bleue = −5).

### 1.7 Quartiers prioritaires (QPV) — INSEE Flash Occitanie, déc. 2024 (contours au 01/01/2024)

- Aucun QPV recensé sur la commune (INSEE, 2024).

---

## 2. HYPOTHÈSES

**Loyers meublés HC retenus (€/m²/mois) — HYPOTHÈSE, confiance faible**

| Typo | Bas | Central | Haut | Retenu |
|---|---:|---:|---:|---:|
| T1 | 16 | 18 | 20 | 17 |
| T2 | 13 | 14,5 | 16 | 13,75 |
| T3 | 11,5 | 12,5 | 14 | 12 |

Méthode : aucune donnée officielle par typologie téléchargeable (CSV carte des loyers inaccessible depuis la session) ; fourchettes construites à partir des sources secondaires listées en 1.2, avec un loyer au m² plus élevé pour les petites surfaces. À remplacer par 3 comparables meublés récents par typologie.

Autres : copro inconnue 30 €/m²/an, taxe foncière 1,5 mois de loyer, sans travaux, mobilier par défaut, vacance 1 mois (1,5 pour T1).

---

## 3. LECTURE — autofinancement possible ?

Calculs : `src/agent/marche/biens_types.py` (scripts testés). Profil : 3,90 % / 25 ans, apport ≤ 20 k€, TMI 11 %.

| Bien type | Prix | Loyer | Rdt brut | **Cash-flow après impôt** | Prix max CF ≥ 0 | Décote nécessaire | Capacité |
|---|---:|---:|---:|---:|---:|---:|:---:|
| T2 commune (médiane DVF), 43 m² | 137 815 € | 591 € | 5,1 % | **-467 €** | 53 575 € | -61,1 % | ✅ |
| T2 commune (1er quartile DVF), 43 m² | 130 720 € | 591 € | 5,4 % | **-427 €** | 53 580 € | -59,0 % | ✅ |
| T3 commune (médiane DVF), 62 m² | 186 620 € | 744 € | 4,8 % | **-666 €** | 68 749 € | -63,2 % | ❌ hors budget |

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
- [INSEE — Dossier complet 34123](https://www.insee.fr/fr/statistiques/2011101?geo=COM-34123)
- [API Géorisques](https://georisques.gouv.fr/api/v1/gaspar/risques)
- [legifiscal — hausse DMTO 2025](https://www.legifiscal.fr/actualites-fiscales/4107-frais-notaire-hausse-05-point-votee-27-departements.html)
