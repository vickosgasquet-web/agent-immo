# Fiche marché — Pérols (34198)

> Rôle : **métropole de Montpellier — patrimonial** · Fiche du **2026-12-01** · À rafraîchir après le **2027-03-01**
> Données : `data/marches/perols.yaml` · Ventes DVF filtrées : `data/dvf/34198.csv`

## En bref

1. Commune de la **métropole de Montpellier**, hors encadrement des loyers (dispositif limité à Montpellier).
2. Voir la synthèse comparative `data/marches/synthese-zones.md` : **aucun autofinancement possible** au prix du marché (décote nécessaire > 59 %).

---

## 1. FAITS (sourcés)

### 1.1 Prix de vente réels — DVF (appartements anciens)

Source : DVF géolocalisées (Etalab/DGFiP), files.data.gouv.fr/geo-dvf/latest, commune 34198 (généré le 2026-12-01). Filtre : ventes d'un seul appartement ancien (hors VEFA), 9–200 m², 300–10 000 €/m², dépendances tolérées.

| Année | Ventes | Médiane €/m² | Q1 – Q3 €/m² | Prix médian |
|---|---:|---:|---|---:|
| 2021 | 30 | 4 128 | 3 425 – 4 725 | 227 500 € |
| 2022 | 32 | 4 413 | 3 671 – 4 888 | 217 400 € |
| 2023 | 26 | 4 778 | 4 284 – 5 120 | 252 625 € |
| 2024 | 24 | 4 382 | 4 000 – 5 245 | 223 775 € |
| 2025 | 30 | 4 255 | 3 298 – 4 838 | 228 000 € |

Évolution de la médiane : **-2,9 %** sur 1 an · **-3,6 %** sur 3 ans · **+3,1 %** sur 4 ans

**Par typologie (2024–2025)**

| Typo | Ventes | Médiane €/m² | Q1 – Q3 | Prix médian | Surface médiane |
|---|---:|---:|---|---:|---:|
| T1 | 4 | 4 700 | 3 568 – 5 708 | 113 450 € | 21 m² |
| T2 | 21 | 4 420 | 3 744 – 5 181 | 190 000 € | 43 m² |
| T3 | 26 | 4 212 | 3 516 – 4 838 | 297 500 € | 65,5 m² |
| T4+ | 3 | 4 127 | 3 936 – 4 130 | 317 770 € | 77 m² |

### 1.2 Loyers et encadrement

- Pas de source spécifique : hypothèses dérivées de Montpellier (légèrement inférieures).
- Encadrement : **non concerné**.

### 1.3 Démographie, logement, emploi — INSEE

Source : INSEE, Dossier complet COM-34198 (https://www.insee.fr/fr/statistiques/2011101?geo=COM-34198), consulté le 2026-12-01.

| Indicateur | Valeur |
|---|---|
| Population | 8 788 (2012) → 8 985 (2017) → 9 615 (2023) |
| Logements vacants | 5,4 % (2012) → 5,8 % (2017) → 5,8 % (2023) |
| Résidences principales louées | 32,9 % (dont HLM 3,5 %) ; ancienneté moyenne des locataires 6 ans |
| Petits logements (rés. principales) | 1 pièce 8 % · 2 pièces 11,5 % |
| Chômage 15–64 ans (recensement) | 13,6 % (2012) → 12,6 % (2017) → 10,8 % (2023) |
| Niveau de vie médian / taux de pauvreté | 30 080 € / 10 % |
| Étudiants (part des 15–64 ans) / scolarisés 18–24 ans | 10,1 % / 457 |

### 1.5 Fiscalité locale

- Taux de taxe foncière : non recherché à ce stade.
- Droits de mutation de l'Hérault à 5 % depuis avril/mai 2025, jusqu'au 31/03/2028 (legifiscal, Banque des Territoires) : hypothèse de frais à 8 % confirmée.

### 1.6 Risques — Géorisques

Source : API Géorisques (georisques.gouv.fr/api/v1), consultée le 2026-12-01.

- Risques recensés : Inondation, Mouvement de terrain, Radon, Transport de marchandises dangereuses.
- Plans de prévention : PPRI_Pérols (PPRN-I, modifié le 14/04/2025).
- Sismicité : 1 - TRES FAIBLE · radon : classe 1.
- **11 arrêtés CatNat** : 9 inondations et/ou coulées de boue, 1 tempête, 1 chocs mécaniques liés à l'action des vagues. Derniers : 19/12/2025 Inondations et/ou Coulées de Boue, 29/09/2026 Inondations et/ou Coulées de Boue.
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
| T2 commune (médiane DVF), 43 m² | 190 060 € | 624 € | 3,9 % | **-738 €** | 58 021 € | -69,5 % | ❌ hors budget |
| T2 commune (1er quartile DVF), 43 m² | 160 992 € | 624 € | 4,7 % | **-570 €** | 58 019 € | -64,0 % | ❌ hors budget |
| T3 commune (médiane DVF), 65,5 m² | 275 886 € | 835 € | 3,6 % | **-1138 €** | 79 998 € | -71,0 % | ❌ hors budget |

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
- [INSEE — Dossier complet 34198](https://www.insee.fr/fr/statistiques/2011101?geo=COM-34198)
- [API Géorisques](https://georisques.gouv.fr/api/v1/gaspar/risques)
- [legifiscal — hausse DMTO 2025](https://www.legifiscal.fr/actualites-fiscales/4107-frais-notaire-hausse-05-point-votee-27-departements.html)
