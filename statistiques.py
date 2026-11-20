import streamlit as st
import pandas as pd
import plotly.express as px

st.title("Statistiques")

dpe_data = pd.read_csv("dpe_data_cleaned.csv")

# supression des valeurs abbérantes
def manage_outlier(col, low=0.01, high=0.99):
    q_low = col.quantile(low)
    q_high = col.quantile(high)
    return col.clip(lower=q_low, upper=q_high)

dpe_data["cout_chauffage"] = manage_outlier(dpe_data["cout_chauffage"])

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

# Graphique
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

grid = st.grid(2)
with grid.cell(column_span="all"):
    taille_echantillon = st.slider(label = "taille de l'échantillon", min_value=500, max_value= 10000, width="stretch")

    choix_expique = st.selectbox(
    "Varibale explicative",
    ("surface_habitable_logement", "ubat_w_par_m2_k", "annee_construction"), width="stretch")
dpe_data_extrait = dpe_data.sample(n = taille_echantillon)

bble_lot = px.scatter(dpe_data_extrait, x= choix_expique, y="cout_chauffage", trendline="ols", trendline_scope="overall")

st.plotly_chart(bble_lot, use_container_width=True)