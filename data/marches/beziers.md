# Fiche marché — Béziers (34032)

> Rôle : **rendement, priorité 1** · Fiche du **2026-12-01** · À rafraîchir après le **2027-03-01**
> Données chiffrées : `data/marches/beziers.yaml` · Ventes DVF filtrées : `data/dvf/34032.csv`

## En bref (5 lignes)

1. **Prix** : médiane DVF des appartements anciens **1 673 €/m² en 2025** (+3,3 % en 1 an, +22,9 % depuis 2021). La hausse est régulière, sans emballement récent.
2. **Particularité** : le **centre est moins cher que la périphérie** (1 414 contre 1 952 €/m²). Le bâti y est ancien, et le centre est en grande partie classé **QPV « Centre Ville »**.
3. **Loyers** : carte des loyers 2025 à **11,16 €/m² charges comprises (location nue)**, tous appartements confondus. Le détail par typologie et en meublé reste une **hypothèse à confiance faible**.
4. **Demande fragile** : **15,6 % de logements vacants** (très élevé), chômage 22 %, taux de pauvreté 38,8 %. En face : 58 % de locataires et une population en hausse (+5,7 % entre 2017 et 2023).
5. **Conclusion chiffrée** : au prix médian, **aucun bien type ne s'autofinance** (−51 à −293 €/mois). Il faut acheter **18 à 59 % sous la médiane**, ce qui ne représente que **5 à 8 % des ventes réelles de 2024–2025**.

---

## 1. FAITS (sourcés)

### 1.1 Prix de vente réels — DVF (appartements anciens)
Source : DVF géolocalisées (Etalab/DGFiP), `files.data.gouv.fr/geo-dvf/latest`, téléchargées le 2026-12-01.
Filtre : vente d'un seul appartement, hors VEFA, 9–200 m², 300–10 000 €/m². 4 376 ventes retenues sur 2021–2025.

| Année | Ventes | Médiane €/m² | Q1 – Q3 €/m² | Prix médian |
|---|---:|---:|---|---:|
| 2021 | 912 | 1 361 | 1 012 – 1 830 | 78 500 € |
| 2022 | 972 | 1 548 | 1 160 – 2 000 | 86 922 € |
| 2023 | 815 | 1 571 | 1 219 – 2 115 | 90 000 € |
| 2024 | 769 | 1 619 | 1 207 – 2 152 | 90 000 € |
| 2025 | 908 | 1 673 | 1 250 – 2 172 | 91 313 € |

Évolution de la médiane : **+3,3 % sur 1 an**, **+8,1 % sur 3 ans**, **+22,9 % sur 4 ans** (2021 → 2025 ; DVF ne remonte pas au-delà de 5 millésimes).

**Par typologie (2024–2025)**

| Typo | Ventes | Médiane €/m² | Q1 – Q3 | Prix médian | Surface médiane |
|---|---:|---:|---|---:|---:|
| T1 | 154 | 1 789 | 1 474 – 2 476 | 48 000 € | 27 m² |
| T2 | 547 | 1 884 | 1 364 – 2 281 | 80 000 € | 42 m² |
| T3 | 618 | 1 607 | 1 215 – 2 167 | 103 000 € | 62 m² |
| T4+ | 358 | 1 385 | 1 062 – 1 788 | 120 000 € | 85 m² |

**Par distance au centre (Allées Paul Riquet, coordonnées approximatives), 2024–2025**

| Zone | Tous | T1 | T2 | T3 |
|---|---|---|---|---|
| Hypercentre (< 600 m) | 1 414 €/m² (543) | 1 667 (59) | **1 458 (163)** · Q1 1 128 | 1 316 (206) · Q1 1 022 |
| Péricentre (0,6–1,5 km) | 1 633 (598) | 1 915 (66) | 1 765 (194) | 1 563 (210) |
| Périphérie (> 1,5 km) | 1 952 (536) | 1 912 (29) | 2 172 (190) | 2 054 (202) |

Les nombres de ventes sont entre parenthèses. Le centre ancien est **20 à 30 % moins cher** que la périphérie, plus récente.

**Sources secondaires (prix d'annonces ou estimations, tous biens confondus, non retenues pour la notation)**
- PAP : environ 1 956 €/m², +2,8 % sur 1 an, +17,3 % sur 5 ans, prévision 2026 de +2 à +3 %. Quartier le plus cher : Rive Droite (2 906 €/m²). Lu via recherche web.
- PAP : 1 948 €/m² au 01/07/2026. RealAdvisor : 2 284 €/m² en juin 2026.

### 1.2 Loyers
- **Carte des loyers 2025** (DHUP / ministère) : appartements tous types **11,16 €/m²/mois charges comprises**, intervalle de confiance à 95 % de 8,81 à 14,13 €, sur 18 488 annonces. Ce sont des loyers d'annonce prédits pour une **location nue** (T3 2025). *Chiffre relayé par recherche web : le CSV data.gouv n'a pas pu être téléchargé depuis la session.*
- **Annonces étudiantes** (location-etudiant.fr, non datées) : moyenne studio 435 €, moyenne T2 515 €. Exemples meublés : studio 22 m² à 375 €, studio 26 m² à 450 €, T2 40 m² à 600 €, T2 62 m² à 720 € charges comprises.
- **Encadrement des loyers** : Béziers **n'est pas concernée** (à revérifier à chaque rafraîchissement).

### 1.3 Démographie, logement, emploi — INSEE (Dossier complet, RP 2023, consulté le 2026-12-01)
| Indicateur | Valeur |
|---|---|
| Population | 72 970 (2012) → 77 177 (2017) → **81 545 (2023)** |
| **Logements vacants** | 17,4 % (2012) → 16,6 % (2017) → **15,6 % (2023)**, soit 7 614 logements |
| Résidences principales en location | **58,1 %** (dont HLM 16,2 %) ; ancienneté moyenne des locataires 6,8 ans |
| Petits logements parmi les résidences principales | 1 pièce 4,8 % · 2 pièces 17,0 % (en hausse) |
| Chauffage électrique | 54,0 % des résidences principales |
| Chômage des 15–64 ans (recensement) | 23,4 % (2017) → **22,0 % (2023)** ; 15–24 ans : 36,5 % |
| Niveau de vie médian / taux de pauvreté | 18 390 € / **38,8 %** |
| Étudiants (15–64 ans) | 9,7 % ; 2 557 scolarisés de 18 à 24 ans |
| Créations d'entreprises en 2025 | 1 798 |

### 1.4 Enseignement supérieur et projets
- IUT de Béziers (Université de Montpellier) : **environ 600 étudiants**. Cursus ingénieur Polytech en génie industriel à la **rentrée 2026**.
- **Campus Quai Port-Neuf** (environ 500 étudiants), près du centre (Banque des Territoires).
- **Pôle d'échanges multimodal de la gare** : 48,4 M€, livraison prévue fin 2025 (préfecture, juillet 2024 ; à confirmer).
- Nouveau PLU de l'agglomération lancé en juillet 2025.
- *Lacune* : pas de liste sourcée des principaux employeurs à ce stade.

### 1.5 Fiscalité locale
- **Taux communal de taxe foncière sur le bâti : 47,99 %**, inchangé depuis 2014 (délibération de la Ville, vote des taux 2025).
- Taux global estimé autour de 51,7 % avec l'intercommunalité et les taxes spéciales. *Source secondaire, à vérifier sur un avis d'imposition.*
- **Droits de mutation de l'Hérault à 5 %** depuis avril/mai 2025, jusqu'au 31/03/2028. Cela confirme l'hypothèse de frais d'acquisition à 8 %.

### 1.6 Risques — API Géorisques (consultée le 2026-12-01)
- Risques recensés sur la commune : **inondation (crue rapide)**, mouvements de terrain (cavités, éboulements, glissements, tassements), séisme, feu de forêt, radon, industriel, rupture de barrage.
- **PPRN multirisque « Orb »** (34DDTM20110007, modifié le 14/04/2025). Atlas des zones inondables : Orb-Jaur, Libron.
- Sismicité **zone 2 (faible)**, radon **classe 1**, retrait-gonflement des argiles **exposition moyenne** (point centre-ville).
- **26 arrêtés de catastrophe naturelle**, dont 19 pour inondation (dernier en octobre 2019) et 5 pour sécheresse (dernier en janvier 2023).
- ➜ **Le zonage PPRI est à vérifier à l'adresse de chaque annonce** (zone rouge = éliminatoire, zone bleue = −5).

### 1.7 Quartiers prioritaires (QPV) — INSEE Flash Occitanie, décembre 2024 (contours au 01/01/2024)
- **Centre Ville** (environ 19 016 habitants), **Iranget-Grangette** (environ 3 871), **Devèze** (environ 3 225).
- ⚠️ Le QPV Centre Ville couvre **une grande partie du cœur de ville**, c'est-à-dire là où les prix sont les plus bas. L'adresse de chaque annonce est à vérifier sur sig.ville.gouv.fr.

---

## 2. HYPOTHÈSES (à remplacer par des comparables réels)

**Loyers meublés hors charges retenus (€/m²/mois), confiance FAIBLE**

| Typo | Bas | Central | Haut | Retenu (milieu bas-central) |
|---|---:|---:|---:|---:|
| T1 / studio | 13,0 | 15,0 | 17,0 | 14,0 |
| T2 | 10,5 | 12,0 | 13,5 | 11,25 |
| T3 | 9,0 | 10,0 | 11,5 | 9,5 |

Méthode : carte des loyers (nue, charges comprises), majorée d'environ 10 à 15 % pour le meublé, moins environ 1 €/m² de charges, avec un loyer au m² plus élevé pour les petites surfaces. Le tout est recoupé avec les annonces étudiantes. **À remplacer par 3 comparables meublés récents par typologie** dès les premières annonces analysées.

Autres hypothèses : charges de copro inconnues fixées à 30 €/m²/an, taxe foncière à 1,5 mois de loyer, aucuns travaux (bien en état), mobilier par défaut, vacance de 1 mois (1,5 pour le T1).

---

## 3. LECTURE — l'autofinancement est-il possible à Béziers ?

Calculs : `src/agent/marche/biens_types.py` + scripts testés. Profil : 3,90 % sur 25 ans, apport plafonné à 20 k€, TMI 11 %.

| Bien type | Prix | Loyer | Rdt brut | **Cash-flow après impôt** | Prix max pour cash-flow ≥ 0 | Décote nécessaire |
|---|---:|---:|---:|---:|---:|---:|
| T1 hypercentre, 28 m² (médiane) | 44 102 € | 392 € | 10,7 % | **−88,8 €** | 28 065 € | −36 % |
| T2 hypercentre, 45 m² (médiane) | 62 000 € | 506 € | 9,8 % | **−113,2 €** | 41 560 € | −33 % |
| T2 hypercentre, 45 m² (1er quartile) | 50 760 € | 506 € | 12,0 % | **−50,9 €** | 41 564 € | −18 % |
| T2 péricentre, 42,5 m² (médiane) | 72 000 € | 478 € | 8,0 % | **−185,5 €** | 38 511 € | −47 % |
| T2 périphérie, 41 m² (médiane) | 89 500 € | 461 € | 6,2 % | **−292,8 €** | 36 651 € | −59 % |
| T3 hypercentre, 65 m² (médiane) | 88 525 € | 618 € | 8,4 % | **−208,3 €** | 50 927 € | −42 % |
| T3 hypercentre, 65 m² (1er quartile) | 66 430 € | 618 € | 11,2 % | **−85,9 €** | 50 927 € | −23 % |

**Part des ventes réelles 2024–2025 sous le seuil d'autofinancement**

| Typologie | Seuil | Part des ventes | Dont hypercentre |
|---|---|---|---|
| T1 | ≤ 1 002 €/m² | 12 sur 154, soit **8 %** | 6 |
| T2 | ≤ 924 €/m² | 41 sur 547, soit **7 %** | 20 |
| T3 | ≤ 783 €/m² | 29 sur 618, soit **5 %** | 22 |

### Ce que ça signifie
- Béziers **reste la meilleure zone pour le rendement**, mais seulement pour les **petites surfaces de l'hypercentre** (T1/T2) **achetées nettement sous la médiane** : au moins 20 à 35 % de décote.
- Ces biens bon marché se trouvent **surtout dans le QPV Centre Ville** et dans du bâti ancien, souvent avec travaux. Il faut donc s'attendre à un **arbitrage permanent** entre prix (cash-flow) et risque (vacance, état de la copropriété, revente).
- **Point faible** : une vacance de 15,6 % et un chômage de 22 % rendent l'hypothèse « 1 mois de vacance par an » **optimiste dans certaines rues**. Le stress test à 2 mois de vacance est indispensable ici.
- **Leviers à étudier lors du calibrage (étape 5)** : colocation meublée en T3/T4, qui génère plus de loyer par m² ; biens avec un DPE pénalisé mais une décote supérieure au coût des travaux ; biens qui traînent en vente, où la marge de négociation est plus forte.

### Avocat du diable
- Le loyer retenu repose sur une **hypothèse à faible confiance** : si le vrai loyer est plus bas, la décote nécessaire est encore plus forte.
- Les ventes DVF les moins chères incluent des biens **en mauvais état ou occupés**. Un prix de 900 €/m² n'est pas une « affaire » si 15 k€ de travaux sont nécessaires.
- La hausse de +23 % depuis 2021 réduit la décote disponible : on achète moins bien qu'en 2021.

---

## 4. Préparation de la notation (scores ville)

Proposition, à valider lors du calibrage :
- **Demande locative, ville (0–6)** : **3/6**. 58 % de locataires et une population en hausse, mais 15,6 % de vacance et une forte précarité.
- **Dynamique (0–10)** : population **2/3** (+5,7 % en 6 ans) · tendance des prix **3/4** (+23 % en 4 ans, régulière) · emploi et projets **1/3** (chômage 22 %, projets gare et campus modestes) → **6/10**.

## 5. Lacunes à combler
- [ ] Loyers par typologie (CSV carte des loyers 2025, T1-T2 / T3+) : data.gouv injoignable depuis la session.
- [ ] 3 comparables meublés récents par typologie (annonces de location).
- [ ] Contours QPV et PPRI à l'adresse (outil à brancher à l'étape 5).
- [ ] Liste des principaux employeurs, effectif étudiant total, délai moyen de relocation.
- [ ] Taux global de taxe foncière (avis réel ou REI 2025).

## Sources
- [DVF géolocalisées — files.data.gouv.fr/geo-dvf](https://files.data.gouv.fr/geo-dvf/latest/csv/) (téléchargé le 2026-12-01)
- [INSEE — Dossier complet Béziers](https://www.insee.fr/fr/statistiques/2011101?geo=COM-34032)
- [INSEE Flash Occitanie — QPV 2024](https://www.insee.fr/fr/statistiques/8302476)
- [API Géorisques](https://georisques.gouv.fr/api/v1/gaspar/risques?code_insee=34032)
- [Carte des loyers 2025 — data.gouv.fr](https://www.data.gouv.fr/datasets/693aa2feed1bf4da603faa49/)
- [Ville de Béziers — vote des taux 2025](https://www.ville-beziers.fr/fileadmin/user_upload/2025_Vote_taux_d_imposition_taxes_directes_locales_2025.pdf)
- [PAP — Béziers +2,8 % en un an](https://www.pap.fr/actualites/beziers-les-prix-augmentent-encore-de-28-en-un-an-des-quartiers-passent-la-barre-des/a31524)
- [PAP — prix au m² Béziers](https://www.pap.fr/vendeur/prix-m2/beziers-34500-g20599) · [RealAdvisor](https://realadvisor.fr/fr/prix-m2-immobilier/ville-beziers)
- [location-etudiant.fr — Béziers](https://www.location-etudiant.fr/logement-etudiant/Beziers-34032.html)
- [IUT de Béziers](https://www.umontpellier.fr/en/universite/composantes/iut-beziers/) · [Polytech génie industriel 2026](https://www.umontpellier.fr/en/articles/un-cursus-dingenieur-en-genie-industriel-a-beziers-en-septembre-2026/)
- [Banque des Territoires — campus Béziers](https://www.banquedesterritoires.fr/realisation/financement-campus-etudiants-beziers)
- [Préfecture — PEM gare de Béziers](https://www.prefectures-regions.gouv.fr/irecontenu/telechargement/118519/882099/file/CP%20visite%20chantier%20PEM%20B%C3%A9ziers%20-%20170724%20-%20VD%C3%A9f.pdf)
- [legifiscal — hausse DMTO 2025](https://www.legifiscal.fr/actualites-fiscales/4107-frais-notaire-hausse-05-point-votee-27-departements.html) · [Banque des Territoires — DMTO](https://www.banquedesterritoires.fr/trois-departements-sur-quatre-ont-augmente-le-taux-des-droits-de-mutation)
