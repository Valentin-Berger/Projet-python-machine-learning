
import streamlit as st

st.header("Contexte")

st.markdown("""
Le **Diagnostic de Performance Énergétique (DPE)** permet d'évaluer la performance énergétique et climatique d'un logement. 
Il est obligatoire lors de la vente ou de la location d'un bien immobilier.

Son objectif est notamment de mieux informer les occupants sur les performances énergétiques de leur logement et de lutter contre les passoires thermiques, en limitant progressivement leur mise en location.

Cette application a été développée dans le but de mieux comprendre le fonctionnement du DPE, ses indicateurs et les facteurs qui influencent la performance énergétique des logements.
""")

st.markdown("""
Nous proposons une plateforme interactive reposant sur les **déclarations de DPE réalisées dans le département du Rhône en 2021**.
Elle permet d'explorer les données, de visualiser différentes relations entre les caractéristiques des logements et leur performance énergétique, mais également de tester des modèles prédictifs.
""")

st.markdown("### Que retrouverez-vous dans cette application ?")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    - Présentation et exploration des données
    - Visualisations et graphiques interactifs
    """)

with col2:
    st.markdown("""
    - Prédiction de la classe énergétique
    - Estimation de la consommation énergétique
    """)

st.divider()

st.header("Présentation des données")

st.markdown("""
Les données utilisées proviennent des diagnostics de performance énergétique (DPE) et regroupent plusieurs informations relatives aux logements.
Pour faciliter leur compréhension, nous les avons organisées autour de trois grandes thématiques.
""")

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("Localisation et identification")
    st.markdown("""
    Cette première catégorie regroupe les informations permettant d'identifier et de localiser les biens étudiés.

    **Exemples :**
    - Identifiant du DPE
    - Adresse et commune
    - Code postal
    - Coordonnées géographiques
    """)

with col2:
    st.subheader("Caractéristiques du logement")
    st.markdown("""
    Elle rassemble les caractéristiques physiques et structurelles des logements, qui peuvent influencer leur performance énergétique.

    **Exemples :**
    - Type de bâtiment
    - Surface habitable
    - Année de construction
    - Nombre de niveaux
    - Zone climatique
    """)

with col3:
    st.subheader("Performance énergétique et équipements")
    st.markdown("""
    Cette catégorie concerne les éléments intervenant dans la performance énergétique du logement et son évaluation.

    **Exemples :**
    - Étiquette énergétique (A à G)
    - Qualité de l'isolation
    - Systèmes de chauffage
    - Déperditions thermiques
    - Besoins et coûts de chauffage
    """)


