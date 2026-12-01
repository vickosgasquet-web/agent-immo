# Fiche marché — Saint-Jean-de-Védas (34270)

> Rôle : **métropole de Montpellier — patrimonial** · Fiche du **2026-12-01** · À rafraîchir après le **2027-03-01**
> Données : `data/marches/saint-jean-de-vedas.yaml` · Ventes DVF filtrées : `data/dvf/34270.csv`

## En bref

1. Commune de la **métropole de Montpellier**, hors encadrement des loyers (dispositif limité à Montpellier).
2. Voir la synthèse comparative `data/marches/synthese-zones.md` : **aucun autofinancement possible** au prix du marché (décote nécessaire > 59 %).

---

## 1. FAITS (sourcés)

### 1.1 Prix de vente réels — DVF (appartements anciens)

Source : DVF géolocalisées (Etalab/DGFiP), files.data.gouv.fr/geo-dvf/latest, commune 34270 (généré le 2026-12-01). Filtre : ventes d'un seul appartement ancien (hors VEFA), 9–200 m², 300–10 000 €/m², dépendances tolérées.

| Année | Ventes | Médiane €/m² | Q1 – Q3 €/m² | Prix médian |
|---|---:|---:|---|---:|
| 2021 | 57 | 3 906 | 3 164 – 4 216 | 229 800 € |
| 2022 | 76 | 3 977 | 3 599 – 4 411 | 234 018 € |
| 2023 | 43 | 4 110 | 3 864 – 4 450 | 237 920 € |
| 2024 | 54 | 3 916 | 3 565 – 4 392 | 242 850 € |
| 2025 | 65 | 4 045 | 3 571 – 4 376 | 195 110 € |

Évolution de la médiane : **+3,3 %** sur 1 an · **+1,7 %** sur 3 ans · **+3,6 %** sur 4 ans

**Par typologie (2024–2025)**

| Typo | Ventes | Médiane €/m² | Q1 – Q3 | Prix médian | Surface médiane |
|---|---:|---:|---|---:|---:|
| T1 | 9 | 4 069 | 3 733 – 4 082 | 115 000 € | 30 m² |
| T2 | 47 | 3 995 | 3 582 – 4 422 | 177 600 € | 43 m² |
| T3 | 40 | 3 981 | 3 679 – 4 458 | 261 272 € | 64 m² |
| T4+ | 23 | 3 591 | 3 364 – 4 218 | 315 700 € | 84 m² |

### 1.2 Loyers et encadrement

- Pas de source spécifique : hypothèses dérivées de Montpellier (légèrement inférieures).
- Encadrement : **non concerné**.

### 1.3 Démographie, logement, emploi — INSEE

Source : INSEE, Dossier complet COM-34270 (https://www.insee.fr/fr/statistiques/2011101?geo=COM-34270), consulté le 2026-12-01.

| Indicateur | Valeur |
|---|---|
| Population | 8 549 (2012) → 10 008 (2017) → 13 328 (2023) |
| Logements vacants | 4,1 % (2012) → 5,8 % (2017) → 4,5 % (2023) |
| Résidences principales louées | 42,3 % (dont HLM 13,1 %) ; ancienneté moyenne des locataires 4,6 ans |
| Petits logements (rés. principales) | 1 pièce 2,5 % · 2 pièces 19,3 % |
| Chômage 15–64 ans (recensement) | 10,3 % (2012) → 11,7 % (2017) → 10,1 % (2023) |
| Niveau de vie médian / taux de pauvreté | 27 920 € / 12 % |
| Étudiants (part des 15–64 ans) / scolarisés 18–24 ans | 9,5 % / 483 |

### 1.5 Fiscalité locale

- Taux de taxe foncière : non recherché à ce stade.
- Droits de mutation de l'Hérault à 5 % depuis avril/mai 2025, jusqu'au 31/03/2028 (legifiscal, Banque des Territoires) : hypothèse de frais à 8 % confirmée.

### 1.6 Risques — Géorisques

Source : API Géorisques (georisques.gouv.fr/api/v1), consultée le 2026-12-01.

- Risques recensés : Inondation, Mouvement de terrain, Séisme, Feu de forêt, Radon, Transport de marchandises dangereuses.
- Plans de prévention : PPRI_Mosson_BasseVallee (PPRN-I, modifié le 18/08/2025).
- Sismicité : 2 - FAIBLE · radon : classe 1.
- **27 arrêtés CatNat** : 16 inondations et/ou coulées de boue, 1 tempête, 10 sécheresse. Derniers : 19/12/2025 Inondations et/ou Coulées de Boue, 29/09/2026 Inondations et/ou Coulées de Boue.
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
| T1 commune (médiane DVF), 30 m² | 122 070 € | 540 € | 5,3 % | **-419 €** | 46 342 € | -62,0 % | ✅ |
| T2 commune (médiane DVF), 43 m² | 171 785 € | 602 € | 4,2 % | **-647 €** | 55 058 € | -67,9 % | ❌ hors budget |
| T2 commune (1er quartile DVF), 43 m² | 154 026 € | 602 € | 4,7 % | **-548 €** | 55 060 € | -64,3 % | ❌ hors budget |
| T3 commune (médiane DVF), 64 m² | 254 784 € | 784 € | 3,7 % | **-1048 €** | 73 562 € | -71,1 % | ❌ hors budget |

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
- [INSEE — Dossier complet 34270](https://www.insee.fr/fr/statistiques/2011101?geo=COM-34270)
- [API Géorisques](https://georisques.gouv.fr/api/v1/gaspar/risques)
- [legifiscal — hausse DMTO 2025](https://www.legifiscal.fr/actualites-fiscales/4107-frais-notaire-hausse-05-point-votee-27-departements.html)
