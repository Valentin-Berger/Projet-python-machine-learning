import streamlit as st
import joblib
import pandas as pd
import os 

# Définition des chemins vers les répertoires data, img et models
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT_DIR, "data")
MODEL_DIR = os.path.join(ROOT_DIR, "models")


st.header("Estimer votre DPE")

dpe_data = pd.read_csv(os.path.join(DATA_DIR, "dpe_data_cleaned.csv"))
modele = joblib.load(os.path.join(MODEL_DIR,"modele_dpe.joblib"))

var_num = dpe_data.select_dtypes("float64").columns

with st.form("form_estimation"):
    #besoin_chauffage = st.number_input("Consommation électrique annuelle dédiée au chauffage (en KWh)")
    cout_chauffage = st.number_input("Coût annuel du chauffage (en €)")
    hauteur_sous_plafond = st.number_input("Hauteur sous plafond (en m)")
    surface_habitable_logement = st.number_input("Surface habitable (en m²)")

    col1, col2 = st.columns(2)
    with col1:
        ventilation_posterieure_2012 = st.checkbox("La ventilation a été installée après 2012")
    with col2 : 
        isolation_toiture = st.checkbox("La toiture est isolée")

    deperditions_murs = st.selectbox("Qualité de l'isolation des murs", dpe_data["qualite_isolation_murs"].unique())
    type_installation_solaire_n1 = st.selectbox("Type d'installation solaire", dpe_data["type_installation_solaire_n1"].unique())
    type_batiment = st.selectbox("Type de bâtiment", dpe_data["type_batiment"].unique())
    periode_construction = st.selectbox("Période à laquelle votre logement a été construit", dpe_data["periode_construction"].unique())
    type_energie_principale_chauffage = st.selectbox("Type de chauffage principal", dpe_data["type_energie_principale_chauffage"].unique())
    qualite_isolation_murs = st.selectbox("Qualité d'isolation des murs", dpe_data["qualite_isolation_murs"].unique())
    qualite_isolation_menuiseries = st.selectbox("Qualité de l'isolation des menuiseries", dpe_data["qualite_isolation_menuiseries"].unique())
    type_energie_principale_ecs = st.selectbox("Type d'énergie principal de l'eau chaude sanitaire (ECS)", dpe_data["type_energie_principale_ecs"].unique())
    qualite_isolation_plancher_bas = st.selectbox("Qualité d'isolation des planchers", dpe_data["qualite_isolation_plancher_bas"].unique())
    qualite_isolation_enveloppe = st.selectbox("Qualité d'isolation du logement", dpe_data["qualite_isolation_enveloppe"].unique())
    type_installation_ecs = st.selectbox("Type d'installation d'eau chaude sanitaire (ECS)", dpe_data["type_installation_ecs"].unique())
    type_installation_chauffage = st.selectbox("Type d'installation de chauffage", dpe_data["type_installation_chauffage"].unique())


    submit = st.form_submit_button(
            "Estimer mon DPE",
            type="primary",
            use_container_width=True
        )


donnees = {
        "cout_chauffage": cout_chauffage,
        "hauteur_sous_plafond": hauteur_sous_plafond,
        "surface_habitable_logement": surface_habitable_logement,
        #"besoin_chauffage": besoin_chauffage,
        "ventilation_posterieure_2012": ventilation_posterieure_2012,
        "isolation_toiture": isolation_toiture,
        "deperditions_murs": deperditions_murs,
        "type_installation_solaire_n1": type_installation_solaire_n1,
        "type_batiment": type_batiment,
        "periode_construction": periode_construction,
        "type_energie_principale_chauffage": type_energie_principale_chauffage,
        "qualite_isolation_murs": qualite_isolation_murs,
        "qualite_isolation_menuiseries": qualite_isolation_menuiseries,
        "type_energie_principale_ecs": type_energie_principale_ecs,
        "qualite_isolation_plancher_bas": qualite_isolation_plancher_bas,
        "qualite_isolation_enveloppe": qualite_isolation_enveloppe,
        "type_installation_ecs": type_installation_ecs,
        "type_installation_chauffage": type_installation_chauffage
    }

X = pd.DataFrame([donnees])

for col in ["ventilation_posterieure_2012", "isolation_toiture"]:
        if col in dpe_data.columns:
            if pd.api.types.is_integer_dtype(dpe_data[col].dtype):
                X[col] = X[col].astype(int)


# Vérification des variables attendues par le modèle
if hasattr(modele, "feature_names_in_"):

    variables_modele = list(modele.feature_names_in_)

    variables_manquantes = [
        col for col in variables_modele if col not in X.columns
    ]

    if variables_manquantes:
        st.error(
            f"Variables manquantes : {variables_manquantes}"
        )
        st.stop()

    X = X[variables_modele]

# Prédiction
prediction = modele.predict(X)[0]

couleurs_dpe = {
        "A": "#319834",
        "B": "#79BD3B",
        "C": "#C5D92E",
        "D": "#FCEB32",
        "E": "#F5A623",
        "F": "#E76B25",
        "G": "#D71920"
    }

couleur = couleurs_dpe.get(str(prediction), "#808080")


if submit : 
    col1, col2, col3 = st.columns(3)
    with col2:
        st.subheader("Résultat de votre estimation")

        st.markdown(
            f"""
            <div style="
                background-color: {couleur};
                border-radius: 12px;
                padding: 25px;
                text-align: center;
                color: black;
                max-width: 250px;
            ">
                <p style="font-size: 20px; margin: 0;">Votre DPE</p>
                <h1 style="font-size: 70px; margin: 0;">{prediction}</h1>
            </div>
            """,
            unsafe_allow_html=True
        )

