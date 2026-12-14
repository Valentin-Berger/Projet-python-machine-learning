# DPE Insight

Application web interactive (Streamlit) pour **explorer les diagnostics de performance énergétique (DPE) du Rhône** et **estimer** à partir des caractéristiques d'un logement :

- son **étiquette DPE** (A à G), par classification ;
- sa **consommation d'énergie** (kWh/m²/an et kWh/an), par régression.

Projet réalisé pour GreenTech Solutions (client fictif) dans le cadre du Master 2 SISE, Université Lumière Lyon 2.

## Fonctionnalités

| Page | Contenu |
|---|---|
| Accueil | Indicateurs clés et carte interactive des DPE (un point par logement, coloré selon l'étiquette) |
| Contexte | Présentation du DPE et des données utilisées |
| Statistiques | Filtres par commune et type de logement, 4 graphiques interactifs |
| Estimer votre DPE | Formulaire et prédiction de l'étiquette A à G |
| Estimer votre consommation | Formulaire et prédiction de la consommation, avec fourchette d'erreur |

Documentation détaillée :

- [Rapport sur les modèles ML](docs/rapport_modeles_ML.md)
- [Documentation technique](docs/documentation_technique.md)
- [Documentation fonctionnelle](docs/documentation_fonctionnelle.md)

## Installation

Python 3.11 recommandé.

```bash
git clone <URL_DU_DEPOT>
cd <dossier_du_depot>

# Les données et les modèles sont stockés avec Git LFS
git lfs install
git lfs pull

python3.11 -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt

streamlit run app.py
```

L'application est alors disponible sur http://localhost:8501.

## Structure du dépôt

```
app.py                      point d'entrée Streamlit (navigation entre les pages)
app/                        pages : accueil, contexte, statistiques, estimation, consommation
src/modele_dpe.py           entraînement du modèle de classification DPE
scripts/get_data.py         téléchargement des DPE via l'API ADEME
get_data_conso.py           téléchargement des colonnes utiles à la consommation
nettoyage_conso.py          nettoyage des données de consommation
config_variables.py         variables du modèle de consommation et justification de chaque choix
modele_consommation.py      comparaison des modèles et entraînement du modèle de consommation
amelioration.py             essais d'amélioration du modèle de consommation
profil_donnes.py            profil statistique des données brutes
notebooks/                  nettoyage et exploration du modèle DPE
models/                     modèles entraînés (.joblib) et options des formulaires
data/                       jeux de données (Git LFS)
docs/                       rapport et documentations
```

## Données

Diagnostics de performance énergétique des logements existants du département du Rhône (69), publiés par l'ADEME (jeu `dpe03existant`) et récupérés via l'API open data.

## Modèles, en bref

| Modèle | Tâche | Algorithme | Score sur données de test |
|---|---|---|---|
| DPE | Classification A à G | Random forest | Accuracy 0,83, F1 macro 0,77 |
| Consommation | Régression en kWh/m²/an | HistGradientBoosting | MAE 29,4, RMSE 42,4, R² 0,69 |

Pour la consommation, le découpage train/test est fait **par adresse** afin d'éviter qu'un appartement d'un immeuble serve à l'entraînement et un autre du même immeuble au test.

## Technologies

Python, Streamlit, pandas, NumPy, scikit-learn, Plotly, PyDeck, pyproj.

## État d'avancement

Réalisé : application multi-pages, carte, filtres, graphiques, deux pages de prédiction, documentation.

Non réalisé : export des graphiques et des données, enrichissement par des données open data (température), API des modèles, réentraînement depuis l'application, conteneurisation Docker.