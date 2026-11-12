import streamlit as st
import pandas as pd
from datetime import datetime
from pyproj import Transformer
import base64

# CSS pour la couleurs des titres
st.markdown("""
    <style>
        /* Titres de la zone principale */
        h1,
        h2,
        h3 {
            color: #E8B95D !important ;
        }
    </style>
""", unsafe_allow_html=True)



# Importation des données
dpe_data = pd.read_csv("dpe_data_full.csv")

st.set_page_config(layout="wide")

# Adpatation du df
dpe_data[["Rue", "Code Postal", "Ville"]] = dpe_data["adresse_ban"].str.extract(
    r'^(.+?)\s+(\d{5})\s+(.+)$'
)
dpe_data["Surface"] = dpe_data["surface_habitable_logement"].astype(str) + " m²"
data_print = dpe_data[["Rue", "Code Postal", "Ville", "type_batiment", "Surface", "periode_construction", "etiquette_dpe"]]


# Calcul des KPI
nb_dpe = len(dpe_data)
surface_moyenne = dpe_data["surface_habitable_logement"].mean().item()
cout_moyen_chauffage = dpe_data[dpe_data["type_batiment"].isin(["maison", "appartement"])][
    ["cout_chauffage"]
].mean().item()
nombre_communes = dpe_data["Ville"].nunique()
age_moyen_logement = datetime.now().year - (dpe_data["annee_construction"].mean().item())


# Conversion des coordonnées géographique Lambert 93 (utilisé en France) en WGS84 (sysème mondial)
lambert93_to_wgs84 = Transformer.from_crs("EPSG:2154", "EPSG:4326", always_xy=True)
dpe_data["longitude"], dpe_data["latitude"] = lambert93_to_wgs84.transform(
    dpe_data["coordonnee_cartographique_x_ban"], dpe_data["coordonnee_cartographique_y_ban"])

# Supression des erreurs de coordonnées en n'acceptant les point de la France métropolitaine uniquement
dpe_data = dpe_data[
    dpe_data["latitude"].between(41, 52) &
    dpe_data["longitude"].between(-6, 10)
].copy()


# Side Bar
slide_bar = st.sidebar
slide_bar.image("DPE Insight logo.png", width=80)
slide_bar.button("Quelques statistiques")
slide_bar.button("Prédire votre DPE")

with open("DPE Insight logo.png", "rb") as f:
    logo = base64.b64encode(f.read()).decode()

with st.container(horizontal=True, vertical_alignment="center", gap="small"):
    st.image("DPE Insight logo.png", width=100)
    st.title("DPE Insight")
# Titre
with st.container():
    st.write("Mieux comprendre le diagnosiques de performance énergétique de son logement en quelques clics !")


st.subheader("Quelques chiffres clés sur notre jeu de données")
# KPI
grid = st.grid(4)
with grid.cell(column_span="all"):
    grid.metric("Nombre de déclaration DPE", f"{nb_dpe:,.0f}".replace(",", " "), border=True)
    grid.metric("Surface moyenne des logements", f"{surface_moyenne:.0f} m²", border=True)
    grid.metric("Age moyen des logements", f"{age_moyen_logement:.0f} ans", border=True)
    grid.metric("Cout moyen du chauffage", f"{cout_moyen_chauffage:.0f} €", border=True)

# Carte simple des déclaration DPE
st.subheader("Répartition géographique des DPE")

st.map(
    dpe_data,
    latitude="latitude",
    longitude="longitude"
)

# Extrait du jeu de données
#st.dataframe(data_print,
#             width='content', 
#             hide_index=True,
#             column_config={
#             "type_batiment" : "Type de batiment",
#             "surface_habitable_logement": "Surface habitable",
#             "periode_construction" : "Periode de construction",
#             "etiquette_dpe": "Etiquette DPE"})