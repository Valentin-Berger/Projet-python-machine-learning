# Rapport sur les modèles de machine learning

Projet DPE Insight, M2 SISE, Université Lumière Lyon 2.

## 1. Contexte et objectifs

Enedis souhaite évaluer l'impact de la classe de **diagnostic de performance énergétique (DPE)** sur la consommation des logements. GreenTech Solutions, société de services fictive, développe une application qui permet à un particulier d'estimer l'étiquette DPE de son logement et sa consommation d'énergie.

Deux modèles sont construits :

| Modèle | Question | Type | Sortie |
|---|---|---|---|
| DPE | Quelle est l'étiquette du logement ? | Classification multiclasse | Lettre de A à G |
| Consommation | Combien le logement consomme-t-il ? | Régression | kWh/m²/an, puis kWh/an |

## 2. Les données

Les données proviennent de la base publique de l'ADEME (jeu `dpe03existant`, logements existants), récupérées par l'API pour le **département du Rhône**.

Chiffres clés du jeu utilisé pour la consommation, avant et après nettoyage :

| Indicateur | Valeur |
|---|---|
| Lignes téléchargées | 519 296 |
| Lignes conservées après nettoyage | 505 617 (97,4 %) |
| Adresses distinctes | 96 379 |
| Communes | 382 |
| Consommation médiane | 131 kWh/m²/an |
| Consommation moyenne | 150 kWh/m²/an |
| Adresses avec plusieurs DPE | 49,1 % |

Ce dernier point est important : près de la moitié des adresses ont plusieurs DPE (appartements d'un même immeuble), ce qui a des conséquences sur la validation (voir 5.2).

## 3. Nettoyage

### Consommation (script `nettoyage_conso.py`, journal dans `journal_nettoyage.txt`)

| Étape | Traitement | Lignes retirées |
|---|---|---|
| 1 | Immeubles entiers (consommation de tout le bâtiment) | 12 154 |
| 1 | DPE issus d'une étude RT2012 (autre méthode de calcul) | 8 |
| 1 | Cible ou surface manquante | 197 |
| 1 | Surfaces invraisemblables (appartement hors 9-250 m², maison hors 15-400 m²) | 604 |
| 1 | Consommation hors de 15 à 600 kWh/m²/an | 716 |
| 2 | Hauteur sous plafond hors de 2 à 4 m | valeur mise à vide (1 939), ligne gardée |
| 3 | Manquants qui ont un sens : pas de comble perdu, installation individuelle pour une maison | recodés |
| 4 | Regroupement de modalités : 47 libellés d'émetteurs en 8 familles, 13 énergies de chauffage en 7, 14 énergies d'eau chaude en 8 | |

### Classification (notebook et `src/modele_dpe.py`)

On retire les immeubles, les doublons et les lignes sans étiquette. On supprime aussi les variables d'identification, les coordonnées, les déperditions détaillées et d'autres variables redondantes avec l'étiquette.

## 4. Modèle de classification de l'étiquette DPE

### Méthodologie

- **Algorithme** : forêt aléatoire (`RandomForestClassifier`), 50 arbres, profondeur maximale 30, au moins 3 observations par feuille.
- **Prétraitement** (pipeline scikit-learn) : médiane pour les variables numériques manquantes, valeur « Inconnu » puis encodage one-hot pour les variables qualitatives, valeur −1 pour l'isolation de la toiture.
- **Validation** : 80 % pour l'entraînement, 20 % pour le test, découpage stratifié sur l'étiquette.

### Résultats

Sur le jeu de test : **accuracy 0,83**, F1 macro 0,77, F1 pondéré 0,83.

| Classe | Précision | Rappel | F1 |
|---|---|---|---|
| A | 0,75 | 0,61 | 0,67 |
| B | 0,71 | 0,59 | 0,65 |
| C | 0,89 | 0,90 | 0,89 |
| D | 0,81 | 0,84 | 0,82 |
| E | 0,78 | 0,77 | 0,77 |
| F | 0,75 | 0,70 | 0,73 |
| G | 0,87 | 0,79 | 0,83 |

### Interprétation

- Le modèle classe correctement environ 5 logements sur 6.
- Les erreurs se font presque toujours **vers une classe voisine** : un D mal classé est quasi toujours prédit C ou E. C'est cohérent avec la nature ordonnée de l'étiquette.
- Les classes **A et B**, rares dans les données, sont les moins bien reconnues (rappel autour de 0,6).
- Les variables de besoin et de coût de chauffage sont très liées à l'étiquette, car elles sont issues du même calcul. Elles rendent la prédiction précise, mais demandent à l'utilisateur des valeurs qu'il connaît mal.

## 5. Modèle de régression de la consommation

### 5.1 Cible et variables

- **Cible** : `conso_5_usages_par_m2_ef`, la consommation d'énergie finale en kWh/m²/an pour les cinq usages du DPE (chauffage, eau chaude, refroidissement, éclairage, auxiliaires). On prédit au m² plutôt que le total, car le total dépend surtout de la surface. La consommation annuelle est ensuite égale à la prédiction par m² multipliée par la surface.
- **19 variables** : 4 numériques (surface, hauteur sous plafond, niveaux, étage) et 15 qualitatives (type de bâtiment, période de construction, inertie, cinq qualités d'isolation, énergie et installation de chauffage, émetteurs, énergie et installation d'eau chaude, solaire thermique, commune). Chaque choix est justifié dans `config_variables.py`.
- **Variables écartées volontairement** : le total de consommation (fuite de données, c'est la cible multipliée par la surface) et l'**étiquette DPE**, qui est calculée à partir de la consommation.

### 5.2 Validation : découpage par adresse

Comme 49 % des adresses ont plusieurs DPE, un découpage aléatoire placerait des appartements d'un même immeuble des deux côtés. Le modèle serait testé sur des logements quasi identiques à ceux qu'il a vus.

On découpe donc **par adresse** (`GroupShuffleSplit`, 80/20) : 407 321 lignes en entraînement, 98 296 en test, sur des adresses jamais vues. Le contrôle suivant mesure l'effet :

| Découpage | RMSE (kWh/m²) | R² |
|---|---|---|
| Aléatoire (gonflé) | 39,8 | 0,721 |
| **Par adresse (retenu)** | **42,4** | **0,689** |

### 5.3 Comparaison des modèles

Le prétraitement est inclus dans le pipeline et calculé sur l'entraînement seul : médiane pour les numériques, valeur « inconnu » et one-hot pour les qualitatives, modalités rares regroupées.

| Modèle | MAE (kWh/m²) | RMSE (kWh/m²) | R² | MAE total (kWh/an) |
|---|---|---|---|---|
| Baseline (médiane) | 56,79 | 78,51 | −0,07 | 3 892 |
| Ridge | 36,52 | 50,25 | 0,56 | 2 464 |
| Random forest | 29,58 | 43,25 | 0,68 | 1 963 |
| **HistGradientBoosting** | **29,35** | **42,37** | **0,69** | **1 960** |

Le modèle retenu est le **HistGradientBoosting** (800 itérations, taux d'apprentissage 0,05, 31 feuilles maximum, régularisation L2), choisi pour son RMSE le plus bas. Il est ensuite réentraîné sur toutes les données avant sauvegarde.

### 5.4 Essais d'amélioration (`amelioration.py`)

| Essai | RMSE | R² |
|---|---|---|
| Référence | 43,57 | 0,679 |
| Cible en logarithme | 43,55 | 0,679 |
| Plus d'itérations, feuilles plus petites, régularisation | 43,00 | 0,687 |
| Arbres plus profonds | 43,13 | 0,685 |
| Ajout de la commune | 42,78 | 0,690 |
| Ajout des coordonnées | 42,56 | 0,694 |
| Ajout de l'étiquette DPE (essai de contrôle, non retenu) | 21,23 | 0,924 |

Les gains de réglage sont faibles : on atteint un plateau autour de R² = 0,69. La commune a été retenue (l'utilisateur la connaît) ; les coordonnées ne l'ont pas été (trop précises pour un formulaire). L'étiquette DPE ferait presque doubler le score, mais elle est calculée à partir de la consommation : l'utiliser reviendrait à donner la réponse au modèle.

### 5.5 Interprétation

**Lecture des métriques.** L'erreur absolue moyenne (MAE) est de 29 kWh/m²/an et l'erreur quadratique (RMSE) de 42, pour une consommation médiane de 131. L'erreur typique est donc d'environ 20 à 25 %. Le R² de 0,69 signifie que le modèle explique 69 % des différences de consommation entre logements. En kWh/an, l'erreur moyenne est d'environ 1 960.

**Variables explicatives.** L'importance par permutation (hausse du RMSE en kWh/m² quand on mélange la variable) donne :

| Variable | Importance |
|---|---|
| Qualité de l'isolation des murs | 13,8 |
| Énergie du chauffage principal | 11,5 |
| Surface habitable | 10,5 |
| Qualité de l'isolation de l'enveloppe | 9,3 |
| Période de construction | 7,7 |
| Isolation des combles perdus | 4,6 |
| Isolation du plancher bas | 3,3 |
| Isolation des menuiseries | 2,8 |
| Type de bâtiment | 2,7 |
| Énergie de l'eau chaude | 1,9 |

L'isolation, au total, est le premier levier, suivie de l'énergie de chauffage et de la surface. Ces résultats sont cohérents avec la physique du bâtiment.

**Limite de fond.** La valeur prédite est une consommation théorique selon la méthode du DPE, non la facture réelle. Le comportement des occupants n'est pas pris en compte, et le diagnostic contient des détails techniques absents du formulaire (rendement de la chaudière, ponts thermiques, orientation). Ceci explique que le R² ne dépasse pas 0,7.

## 6. Limites et perspectives

- **Données** : uniquement le Rhône. Les prédictions ne se généralisent pas à d'autres climats.
- **Classification** : le découpage est aléatoire, sans regroupement par adresse. Le score de 0,83 est probablement optimiste, pour la même raison que celle de la section 5.2. Les entrées de chauffage (besoin et coût) sont difficiles à fournir pour un particulier.
- **Régression** : un plateau autour de R² = 0,69 avec les variables du formulaire.
- **Pistes** : enrichir avec des données open data (température, altitude), réentraîner à partir de nouveaux DPE, exposer les modèles par API, conteneuriser l'application, calibrer l'incertitude par classe de logement.

## 7. Reproductibilité

Le code, les scripts de téléchargement et de nettoyage, les journaux (`journal_nettoyage.txt`, `resultats_modeles.txt`, `resultats_amelioration.txt`) et la documentation technique permettent de reproduire l'ensemble. Les graines aléatoires sont fixées (42).