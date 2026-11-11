import streamlit as st
import pandas as pd

# Add a selectbox to the sidebar:
slide_bar = st.sidebar

slide_bar.button("Quelques statistiques")
slide_bar.button("Prédire votre étiquette DPE")

dpe_data = pd.read_csv("dpe_data_full.csv")
dpe_data[["Rue", "Code Postal", "Ville"]] = dpe_data["adresse_ban"].str.extract(
    r'^(.+?)\s+(\d{5})\s+(.+)$'
)
dpe_data["Surface en m2"] = dpe_data["surface_habitable_logement"].astype(str) + " m²"
data_print = dpe_data[["Rue", "Code Postal", "Ville", "type_batiment", "Surface en m2", "periode_construction", "etiquette_dpe"]]
st.dataframe(data_print.head(1000),
             width='content', 
             hide_index=True,
             column_config={
             "type_batiment" : "Type de batiment",
             "surface_habitable_logement": "Surface habitable",
             "periode_construction" : "Periode de construction",
             "etiquette_dpe": "Etiquette DPE"})