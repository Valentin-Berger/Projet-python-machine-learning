# Projet-python-machine-learning

DPE Insight est une application interactive développée avec Streamlit permettant d'explorer les diagnostics de performance énergétique (DPE) des logements et d'estimer leur classe énergétique à l'aide d'un modèle de Machine Learning.

## Fonctionnalités

- Accueil : présentation du projet et indicateurs clés du jeu de données.
- Statistiques : exploration et visualisation des données DPE.
- Estimation : prédiction de la classe énergétique d'un logement à partir de ses caractéristiques.
- Cartographie : visualisation géographique des logements étudiés.

## Installation

1. Cloner le dépôt

`git clone https://github.com/Valentin-Berger/Projet-python-machine-learning.git`

2. Accéder au dossier du projet

`cd Projet-python-machine-learning`

3. Créer un environnement virtuel

Python 3.12 est recommandé.

`python3.12 -m venv venv`

Activer l'environnement virtuel :

macOS / Linux

`source venv/bin/activate`

Windows

`venv\Scripts\activate`

4. Installer les dépendances

`pip install -r requirements.txt`

5. Lancer l'application

`streamlit run app/app.py`

L'application sera accessible depuis votre navigateur à l'adresse :

http://localhost:8501

## Technologies utilisées
- Python : langage de programmation.
- Streamlit : développement de l'application web interactive.
- Pandas / NumPy : manipulation et traitement des données.
- Scikit-learn : entraînement et utilisation des modèles de Machine Learning.
- Plotly : visualisations interactives.
- PyDeck : carte intéractive.

## Données
Les données utilisées proviennent de la base publique des diagnostics de performance énergétique (DPE) de l'ADEME.

## Projet universitaire

Projet réalisé dans le cadre du Master 2 Informatique, parcours Statistique et Informatique pour la Science des Données (SISE), à l'Université Lumière Lyon 2.