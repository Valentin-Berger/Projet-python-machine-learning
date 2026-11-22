import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
import os

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT_DIR, "data")

st.title("Statistiques")


st.subheader("Filtres")

dpe_data = pd.read_csv(os.path.join(DATA_DIR,"dpe_data_cleaned.csv"))

# Liste pour le filtre ville
lst_villes = list(dpe_data["nom_commune_ban"].unique())
lst_villes.insert(0, "Toutes")

# Filtre Ville et type de logement
col1, col2 = st.columns(2)
with col1:
    filtre_ville = st.selectbox("Ville", lst_villes)
with col2:
    filtre_type_logement = st.selectbox("Type de logement", ("tout", "appartement", "maison"))

st.divider()

# Filtrage de la dataframe
if filtre_ville != "Toutes":
    dpe_data = dpe_data[dpe_data["nom_commune_ban"] == filtre_ville]

if filtre_type_logement != "tout":
    dpe_data = dpe_data[dpe_data["type_batiment"] == filtre_type_logement]

# Borne minimium et maximum pour le slider du nombre d'indivdus dans le nuage de points
slider_min = 500
slider_max = 10000

# Gestion des cas ou on a moins de 10000 individus en filtrant pour le slider
if len(dpe_data) <= 500 : 
        slider_min = 1
        slider_max = len(dpe_data) 
elif len(dpe_data) < 10000:
    slider_min = 500
    slider_max = len(dpe_data)

# Couleurs des barres du graphique de répartiton des DPE
colors = {
    "A": "#319834",
    "B": "#79BD3B",
    "C": "#C5D92E",
    "D": "#FCEB32",
    "E": "#F5A623",
    "F": "#E76B25",
    "G": "#D71920"
}

# Comptage des DPE
dpe_counts = (
    dpe_data["etiquette_dpe"]
    .value_counts()
    .reindex(list("ABCDEFG"), fill_value=0)
    .rename_axis("Classe energétique")
    .reset_index(name="Nombre de DPE")
)



# Graphique de la répartiton des DPE
fig = px.bar(
    dpe_counts,
    x="Classe energétique",
    y="Nombre de DPE",
    color="Classe energétique",
    color_discrete_map=colors,
    category_orders={"Classe energétique": list("ABCDEFG")},
    hover_data={"Classe energétique": True, "Nombre de DPE": True}
)
st.subheader("Répartion des classes energétiques")
st.plotly_chart(fig, use_container_width=True)


titre = st.empty()

# sélection du nombre d'individus a afficher dans le nuage de point et de la variable en abscisse 
col1, col2 =  st.columns(2)
with col1:
    taille_echantillon = st.slider(label = "taille de l'échantillon", min_value=slider_min, max_value=slider_max, width="stretch")
with col2:
    choix_expique = st.selectbox(
    "Varibale explicative",
    ("surface_habitable_logement", "ubat_w_par_m2_k", "annee_construction"), width="stretch")
dpe_data_extrait = dpe_data.sample(n = taille_echantillon)

# Nuage de point du cout du chauffage en fonction des variables "surface_habitable_logement", "ubat_w_par_m2_k", "annee_construction" au choix
titre.subheader(f"Cout du chauffage en fonction de {choix_expique} pour {taille_echantillon} DPE")
bble_lot = px.scatter(dpe_data_extrait, x=choix_expique, y="cout_chauffage", trendline="ols", trendline_scope="overall")
st.plotly_chart(bble_lot, use_container_width=True)

# Histogramme de la surface habitable des logements
st.subheader("Distribution de la surface habitable des logements")
hist = px.histogram(dpe_data, x="surface_habitable_logement", nbins=30)
st.plotly_chart(hist)

# Boxplot des besoin de chauffage en fonction de la classe énergétique
st.subheader("Boxplot du besoin en chauffage en fonction de la classe energétique")
st.caption("Transformation logarithmique pour enlever l'asymétrie de la distribution")
boxplot = px.box(dpe_data, 
                 x="etiquette_dpe", 
                 y=np.log1p(dpe_data["besoin_chauffage"]), 
                 category_orders={"etiquette_dpe": list("ABCDEFG")})
st.plotly_chart(boxplot)
