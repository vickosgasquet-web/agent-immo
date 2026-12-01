# Fiche marché — Lattes (34129)

> Rôle : **métropole de Montpellier — patrimonial** · Fiche du **2026-12-01** · À rafraîchir après le **2027-03-01**
> Données : `data/marches/lattes.yaml` · Ventes DVF filtrées : `data/dvf/34129.csv`

## En bref

1. Commune de la **métropole de Montpellier**, hors encadrement des loyers (dispositif limité à Montpellier).
2. Voir la synthèse comparative `data/marches/synthese-zones.md` : **aucun autofinancement possible** au prix du marché (décote nécessaire > 59 %).

---

## 1. FAITS (sourcés)

### 1.1 Prix de vente réels — DVF (appartements anciens)

Source : DVF géolocalisées (Etalab/DGFiP), files.data.gouv.fr/geo-dvf/latest, commune 34129 (généré le 2026-12-01). Filtre : ventes d'un seul appartement ancien (hors VEFA), 9–200 m², 300–10 000 €/m², dépendances tolérées.

| Année | Ventes | Médiane €/m² | Q1 – Q3 €/m² | Prix médian |
|---|---:|---:|---|---:|
| 2021 | 164 | 4 291 | 3 898 – 4 866 | 233 100 € |
| 2022 | 144 | 4 549 | 3 957 – 5 024 | 248 593 € |
| 2023 | 116 | 4 834 | 3 942 – 5 181 | 255 000 € |
| 2024 | 102 | 4 628 | 4 094 – 5 089 | 244 850 € |
| 2025 | 141 | 4 658 | 4 107 – 5 163 | 245 500 € |

Évolution de la médiane : **+0,6 %** sur 1 an · **+2,4 %** sur 3 ans · **+8,6 %** sur 4 ans

**Par typologie (2024–2025)**

| Typo | Ventes | Médiane €/m² | Q1 – Q3 | Prix médian | Surface médiane |
|---|---:|---:|---|---:|---:|
| T1 | 13 | 4 648 | 4 107 – 5 050 | 110 000 € | 22 m² |
| T2 | 100 | 4 763 | 4 331 – 5 155 | 200 000 € | 42 m² |
| T3 | 94 | 4 612 | 4 182 – 5 079 | 297 400 € | 65 m² |
| T4+ | 36 | 4 377 | 3 741 – 5 391 | 397 400 € | 90,5 m² |

### 1.2 Loyers et encadrement

- Pas de source spécifique : hypothèses dérivées de Montpellier (légèrement inférieures).
- Encadrement : **non concerné**.

### 1.3 Démographie, logement, emploi — INSEE

Source : INSEE, Dossier complet COM-34129 (https://www.insee.fr/fr/statistiques/2011101?geo=COM-34129), consulté le 2026-12-01.

| Indicateur | Valeur |
|---|---|
| Population | 15 719 (2012) → 16 564 (2017) → 17 351 (2023) |
| Logements vacants | 3,3 % (2012) → 4 % (2017) → 3,6 % (2023) |
| Résidences principales louées | 36,5 % (dont HLM 6,6 %) ; ancienneté moyenne des locataires 6 ans |
| Petits logements (rés. principales) | 1 pièce 5,2 % · 2 pièces 19,9 % |
| Chômage 15–64 ans (recensement) | 11,6 % (2012) → 12,5 % (2017) → 9,1 % (2023) |
| Niveau de vie médian / taux de pauvreté | 29 720 € / 11 % |
| Étudiants (part des 15–64 ans) / scolarisés 18–24 ans | 9,8 % / 696 |

### 1.5 Fiscalité locale

- Taux de taxe foncière : non recherché à ce stade.
- Droits de mutation de l'Hérault à 5 % depuis avril/mai 2025, jusqu'au 31/03/2028 (legifiscal, Banque des Territoires) : hypothèse de frais à 8 % confirmée.

### 1.6 Risques — Géorisques

Source : API Géorisques (georisques.gouv.fr/api/v1), consultée le 2026-12-01.

- Risques recensés : Inondation, Mouvement de terrain, Feu de forêt, Radon, Transport de marchandises dangereuses.
- Plans de prévention : PPRI_Lattes (PPRN-I, modifié le 14/04/2025).
- Sismicité : 1 - TRES FAIBLE · radon : classe 1.
- **30 arrêtés CatNat** : 24 inondations et/ou coulées de boue, 1 tempête, 2 inondations remontée nappe, 3 sécheresse. Derniers : 20/12/2025 Inondations Remontée Nappe, 29/09/2026 Inondations et/ou Coulées de Boue.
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
| T1 commune (médiane DVF), 22 m² | 102 256 € | 418 € | 4,9 % | **-383 €** | 33 137 € | -67,6 % | ✅ |
| T2 commune (médiane DVF), 42 m² | 200 046 € | 609 € | 3,7 % | **-807 €** | 56 289 € | -71,9 % | ❌ hors budget |
| T2 commune (1er quartile DVF), 42 m² | 181 902 € | 609 € | 4,0 % | **-699 €** | 56 290 € | -69,1 % | ❌ hors budget |
| T3 commune (médiane DVF), 65 m² | 299 780 € | 829 € | 3,3 % | **-1285 €** | 79 333 € | -73,5 % | ❌ hors budget |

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
- [INSEE — Dossier complet 34129](https://www.insee.fr/fr/statistiques/2011101?geo=COM-34129)
- [API Géorisques](https://georisques.gouv.fr/api/v1/gaspar/risques)
- [legifiscal — hausse DMTO 2025](https://www.legifiscal.fr/actualites-fiscales/4107-frais-notaire-hausse-05-point-votee-27-departements.html)
