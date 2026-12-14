# Documentation technique de DPE Insight

Ce document s'adresse aux développeurs qui veulent installer, maintenir ou faire évoluer l'application.

## 1. Architecture

Le projet comporte deux chaînes de traitement indépendantes (classification de l'étiquette, régression de la consommation) qui alimentent la même application Streamlit.

> **Schéma à dessiner avec Draw.io** (`docs/architecture.drawio`, exporté en `docs/architecture.png`). Le contenu est décrit ci-dessous.

```mermaid
flowchart LR
    API[(API ADEME<br/>dpe03existant)] --> G1[scripts/get_data.py]
    API --> G2[get_data_conso.py]

    G1 --> D1[data/dpe_data_full.csv]
    D1 --> N1[notebooks/nettoyage]
    N1 --> D2[data/dpe_data_cleaned.csv]
    D2 --> M1[src/modele_dpe.py]
    M1 --> J1[models/modele_dpe.joblib]

    G2 --> D3[dpe_conso_full.csv]
    D3 --> N2[nettoyage_conso.py]
    N2 --> D4[dpe_conso_clean.csv]
    D4 --> M2[modele_consommation.py]
    M2 --> J2[models/modele_consommation.joblib]
    M2 --> O[models/options_consommation.json]

    D1 --> APP
    D2 --> APP
    J1 --> APP
    J2 --> APP
    O --> APP
    APP[app.py<br/>Streamlit] --> U((Utilisateur))
```

Schéma à reproduire dans Draw.io avec trois colonnes : **sources** (API ADEME), **traitements hors ligne** (scripts de téléchargement, nettoyage, entraînement) et **application** (Streamlit, cinq pages), reliées comme ci-dessus.

## 2. Structure du dépôt

| Élément | Rôle |
|---|---|
| `app.py` | Point d'entrée : configuration de la page, logo, navigation entre les cinq pages (`st.navigation`) |
| `app/accueil.py` | Indicateurs, conversion des coordonnées Lambert 93 en WGS84 (pyproj), carte PyDeck |
| `app/contexte.py` | Texte de présentation |
| `app/statistiques.py` | Filtres et graphiques Plotly |
| `app/estimation.py` | Formulaire et prédiction de l'étiquette DPE |
| `app/consommation.py` | Formulaire et prédiction de la consommation |
| `src/modele_dpe.py` | Entraînement du modèle de classification |
| `scripts/get_data.py`, `get_data_conso.py` | Téléchargement des données via l'API ADEME |
| `nettoyage_conso.py`, `config_variables.py` | Nettoyage et choix des variables de la consommation |
| `modele_consommation.py`, `amelioration.py` | Comparaison, entraînement et amélioration du modèle de consommation |
| `models/` | Modèles entraînés et options des formulaires |
| `data/` | Jeux de données |

## 3. Installation

Prérequis : Python 3.11, Git et Git LFS (les CSV et les modèles sont stockés avec LFS).

```bash
git clone <URL_DU_DEPOT>
cd <dossier_du_depot>
git lfs install && git lfs pull

python3.11 -m venv venv
source venv/bin/activate          # Windows : venv\Scripts\activate
pip install -r requirements.txt

streamlit run app.py              # http://localhost:8501
```

## 4. Packages principaux

| Package | Usage |
|---|---|
| streamlit | Interface web multi-pages |
| pandas, numpy | Manipulation des données |
| scikit-learn | Pipelines de prétraitement, modèles, métriques |
| joblib | Sauvegarde et chargement des modèles |
| plotly | Graphiques interactifs |
| pydeck | Carte interactive |
| pyproj | Conversion des coordonnées géographiques |
| requests | Appels à l'API ADEME |

La liste complète et les versions figurent dans `requirements.txt`.

## 5. Reproduire les données et les modèles

```bash
# Classification DPE
python scripts/get_data.py            # télécharge data/dpe_data_full.csv
# nettoyage : notebooks/nettoyage des données.ipynb -> data/dpe_data_cleaned.csv
python src/modele_dpe.py              # écrit models/modele_dpe.joblib

# Régression de la consommation
python get_data_conso.py              # -> dpe_conso_full.csv (option --test : 2 000 lignes)
python nettoyage_conso.py             # -> dpe_conso_clean.csv, journal_nettoyage.txt
python modele_consommation.py         # -> models/modele_consommation.joblib,
                                      #    models/options_consommation.json, resultats_modeles.txt
```

## 6. Points d'attention pour la maintenance

- **Modèles et formulaires** : `app/consommation.py` lit les listes de choix dans `options_consommation.json`, produit par l'entraînement. Après un réentraînement, copier les deux fichiers ensemble dans `models/`.
- **Colonnes attendues** : les deux pages de prédiction construisent un tableau avec les colonnes exactes du modèle (`feature_names_in_`). Toute variable ajoutée ou retirée à l'entraînement doit l'être aussi dans le formulaire.
- **Découpage train/test** : le modèle de consommation est évalué par adresse (`GroupShuffleSplit`). Ne pas le remplacer par un découpage aléatoire.
- **Mémoire** : les pages Accueil, Statistiques et Estimation chargent un CSV de grande taille. Pour un déploiement, réduire les colonnes ou convertir en Parquet.
- **Mise à jour des données** : relancer le téléchargement, le nettoyage et l'entraînement. Il n'existe pas encore de rafraîchissement depuis l'application.

## 7. Limites techniques actuelles

Pas d'API des modèles, pas de réentraînement depuis l'interface, pas de conteneurisation Docker, pas de déploiement en ligne.