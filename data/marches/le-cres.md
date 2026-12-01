# Fiche marché — Le Crès (34090)

> Rôle : **métropole de Montpellier — patrimonial** · Fiche du **2026-12-01** · À rafraîchir après le **2027-03-01**
> Données : `data/marches/le-cres.yaml` · Ventes DVF filtrées : `data/dvf/34090.csv`

## En bref

1. Commune de la **métropole de Montpellier**, hors encadrement des loyers (dispositif limité à Montpellier).
2. Voir la synthèse comparative `data/marches/synthese-zones.md` : **aucun autofinancement possible** au prix du marché (décote nécessaire > 59 %).

---

## 1. FAITS (sourcés)

### 1.1 Prix de vente réels — DVF (appartements anciens)

Source : DVF géolocalisées (Etalab/DGFiP), files.data.gouv.fr/geo-dvf/latest, commune 34090 (généré le 2026-12-01). Filtre : ventes d'un seul appartement ancien (hors VEFA), 9–200 m², 300–10 000 €/m², dépendances tolérées.

| Année | Ventes | Médiane €/m² | Q1 – Q3 €/m² | Prix médian |
|---|---:|---:|---|---:|
| 2021 | 37 | 3 880 | 3 660 – 4 167 | 205 000 € |
| 2022 | 43 | 4 125 | 3 857 – 4 360 | 186 667 € |
| 2023 | 39 | 4 267 | 4 031 – 4 432 | 204 800 € |
| 2024 | 29 | 4 123 | 3 929 – 4 378 | 208 300 € |
| 2025 | 47 | 4 158 | 3 966 – 4 508 | 203 000 € |

Évolution de la médiane : **+0,8 %** sur 1 an · **+0,8 %** sur 3 ans · **+7,2 %** sur 4 ans

**Par typologie (2024–2025)**

| Typo | Ventes | Médiane €/m² | Q1 – Q3 | Prix médian | Surface médiane |
|---|---:|---:|---|---:|---:|
| T1 | 1 | 8 000 | 8 000 – 8 000 | 280 000 € | 35 m² |
| T2 | 45 | 4 219 | 3 953 – 4 524 | 187 000 € | 45 m² |
| T3 | 26 | 4 128 | 3 914 – 4 260 | 275 450 € | 66 m² |
| T4+ | 4 | 3 227 | 2 226 – 4 012 | 346 770 € | 95,5 m² |

### 1.2 Loyers et encadrement

- Pas de source spécifique : hypothèses dérivées de Montpellier (légèrement inférieures).
- Encadrement : **non concerné**.

### 1.3 Démographie, logement, emploi — INSEE

Source : INSEE, Dossier complet COM-34090 (https://www.insee.fr/fr/statistiques/2011101?geo=COM-34090), consulté le 2026-12-01.

| Indicateur | Valeur |
|---|---|
| Population | 8 430 (2012) → 9 321 (2017) → 9 226 (2023) |
| Logements vacants | 3,1 % (2012) → 5,4 % (2017) → 4,8 % (2023) |
| Résidences principales louées | 31,9 % (dont HLM 10,8 %) ; ancienneté moyenne des locataires 5,9 ans |
| Petits logements (rés. principales) | 1 pièce 1,4 % · 2 pièces 13,4 % |
| Chômage 15–64 ans (recensement) | 10,6 % (2012) → 12,2 % (2017) → 11 % (2023) |
| Niveau de vie médian / taux de pauvreté | 29 080 € / 10 % |
| Étudiants (part des 15–64 ans) / scolarisés 18–24 ans | 10,4 % / 319 |

### 1.5 Fiscalité locale

- Taux de taxe foncière : non recherché à ce stade.
- Droits de mutation de l'Hérault à 5 % depuis avril/mai 2025, jusqu'au 31/03/2028 (legifiscal, Banque des Territoires) : hypothèse de frais à 8 % confirmée.

### 1.6 Risques — Géorisques

Source : API Géorisques (georisques.gouv.fr/api/v1), consultée le 2026-12-01.

- Risques recensés : Mouvement de terrain, Séisme, Feu de forêt, Radon, Transport de marchandises dangereuses.
- Plans de prévention : PPRI_Salaison (PPRN-I, modifié le 14/04/2025).
- Sismicité : 2 - FAIBLE · radon : classe 1.
- **14 arrêtés CatNat** : 12 inondations et/ou coulées de boue, 1 tempête, 1 sécheresse. Derniers : 01/07/2019 Sécheresse, 06/09/2022 Inondations et/ou Coulées de Boue.
- ⚠️ L'inondation n'apparaît pas dans la liste GASPAR, alors que la commune compte 12 arrêtés CatNat inondation et un plan de prévention inondation : risque **bien réel**.
- ➜ Zonage PPRI à vérifier **à l'adresse** de chaque annonce (zone rouge = éliminatoire, bleue = −5).

### 1.7 Quartiers prioritaires (QPV) — INSEE Flash Occitanie, déc. 2024 (contours au 01/01/2024)

- Aucun QPV recensé sur la commune (INSEE, 2024).

---

## 2. HYPOTHÈSES

**Loyers meublés HC retenus (€/m²/mois) — HYPOTHÈSE, confiance faible**

| Typo | Bas | Central | Haut | Retenu |
|---|---:|---:|---:|---:|
| T1 | 17 | 19 | 21 | 18 |
| T2 | 13,5 | 14,5 | 16 | 14 |
| T3 | 11,5 | 13 | 14,5 | 12,25 |

Méthode : aucune donnée officielle par typologie téléchargeable (CSV carte des loyers inaccessible depuis la session) ; fourchettes construites à partir des sources secondaires listées en 1.2, avec un loyer au m² plus élevé pour les petites surfaces. À remplacer par 3 comparables meublés récents par typologie.

Autres : copro inconnue 30 €/m²/an, taxe foncière 1,5 mois de loyer, sans travaux, mobilier par défaut, vacance 1 mois (1,5 pour T1).

---

## 3. LECTURE — autofinancement possible ?

Calculs : `src/agent/marche/biens_types.py` (scripts testés). Profil : 3,90 % / 25 ans, apport ≤ 20 k€, TMI 11 %.

| Bien type | Prix | Loyer | Rdt brut | **Cash-flow après impôt** | Prix max CF ≥ 0 | Décote nécessaire | Capacité |
|---|---:|---:|---:|---:|---:|---:|:---:|
| T2 commune (médiane DVF), 45 m² | 189 855 € | 630 € | 4,0 % | **-736 €** | 58 259 € | -69,3 % | ❌ hors budget |
| T2 commune (1er quartile DVF), 45 m² | 177 885 € | 630 € | 4,2 % | **-664 €** | 58 258 € | -67,2 % | ❌ hors budget |
| T3 commune (médiane DVF), 66 m² | 272 448 € | 808 € | 3,6 % | **-1139 €** | 76 218 € | -72,0 % | ❌ hors budget |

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
- [INSEE — Dossier complet 34090](https://www.insee.fr/fr/statistiques/2011101?geo=COM-34090)
- [API Géorisques](https://georisques.gouv.fr/api/v1/gaspar/risques)
- [legifiscal — hausse DMTO 2025](https://www.legifiscal.fr/actualites-fiscales/4107-frais-notaire-hausse-05-point-votee-27-departements.html)
