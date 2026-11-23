import joblib, pandas as pd, streamlit as st

st.set_page_config(page_title="Prédiction", layout="centered")
model = joblib.load("modele_regression.joblib")
ref = pd.read_csv("dpe_data.csv")

CAT = ["type_batiment", "periode_construction", "qualite_isolation_murs", "qualite_isolation_menuiseries",
       "qualite_isolation_plancher_bas", "type_energie_principale_chauffage", "type_installation_chauffage",
       "type_energie_principale_ecs", "type_installation_ecs"]
options = {c: sorted(ref[c].dropna().astype(str).unique()) for c in CAT}

st.title("Prédire la consommation de votre logement")
surface = st.slider("Surface habitable (m²)", 10, 300, 70)
hauteur = st.slider("Hauteur sous plafond (m)", 2.0, 4.0, 2.5, 0.1)
toiture = int(st.checkbox("Toiture isolée"))
ventil = int(st.checkbox("Ventilation postérieure à 2012"))
choix = {c: st.selectbox(c.replace("_", " ").capitalize(), options[c]) for c in CAT}

if st.button("Prédire"):
    row = pd.DataFrame([{"surface_habitable_logement": surface, "hauteur_sous_plafond": hauteur,
                         "isolation_toiture": toiture, "ventilation_posterieure_2012": ventil, **choix}])
    st.metric("Estimation", f"{model.predict(row)[0]:.0f} €")