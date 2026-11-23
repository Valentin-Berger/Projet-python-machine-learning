"""
Page « Estimer votre consommation » de l'application DPE Insight.

Le modèle (HistGradientBoosting) prédit la consommation d'énergie finale en kWh/m²/an
(chauffage, eau chaude, refroidissement, éclairage, auxiliaires : les 5 usages du DPE).
La consommation annuelle totale = prédiction par m² x surface habitable.
Voir config_variables.py et modele_consommation.py pour le choix des variables et l'entraînement.
"""

import json
import os

import joblib
import numpy as np
import pandas as pd
import streamlit as st

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(ROOT_DIR, "models")

ORDRE_PERIODES = ["avant 1948", "1948-1974", "1975-1977", "1978-1982", "1983-1988", "1989-2000",
                  "2001-2005", "2006-2012", "2013-2021", "après 2021"]
ORDRE_QUALITE = ["insuffisante", "moyenne", "bonne", "très bonne"]


@st.cache_resource
def charger_modele():
    return joblib.load(os.path.join(MODEL_DIR, "modele_consommation.joblib"))


@st.cache_data
def charger_options():
    with open(os.path.join(MODEL_DIR, "options_consommation.json"), encoding="utf-8") as f:
        return json.load(f)


def ordonner(valeurs, ordre):
    """Met les choix dans un ordre logique (ex. du moins bien isolé au mieux isolé)."""
    return [v for v in ordre if v in valeurs] + [v for v in valeurs if v not in ordre]


def defaut(valeurs, prefere):
    """Position du choix le plus courant dans la liste (0 si absent)."""
    return valeurs.index(prefere) if prefere in valeurs else 0


try:
    modele = charger_modele()
    options = charger_options()
except FileNotFoundError:
    st.header("Estimer votre consommation")
    st.error("Le modèle de consommation est introuvable. Lancez `python modele_consommation.py`, "
             "puis copiez `modele_consommation.joblib` et `options_consommation.json` dans le dossier `models/`.")
    st.stop()

cat, num = options["categories"], options["numeriques"]

st.header("Estimer votre consommation d'énergie")
st.write("Décrivez votre logement : le modèle estime sa consommation annuelle d'énergie "
         "(chauffage, eau chaude sanitaire, refroidissement, éclairage et auxiliaires), "
         "d'après les logements du Rhône ayant fait l'objet d'un DPE.")

with st.form("form_consommation"):
    st.subheader("Le logement")
    col1, col2 = st.columns(2)
    with col1:
        type_batiment = st.selectbox("Type de logement", cat["type_batiment"])
        commune = st.selectbox("Commune", cat["nom_commune_ban"],
                               index=cat["nom_commune_ban"].index("Lyon") if "Lyon" in cat["nom_commune_ban"] else 0)
        periode = st.selectbox("Période de construction",
                               ordonner(cat["periode_construction"], ORDRE_PERIODES), index=1)
        surface = st.number_input("Surface habitable (m²)", min_value=9.0, max_value=400.0,
                                  value=float(round(num["surface_habitable_logement"]["mediane"])), step=1.0)
    with col2:
        hauteur = st.number_input("Hauteur sous plafond (m)", min_value=2.0, max_value=4.0,
                                  value=round(num["hauteur_sous_plafond"]["mediane"], 1), step=0.1)
        niveaux = st.number_input("Nombre de niveaux du logement", min_value=1, max_value=5, value=1, step=1)
        etage = st.number_input("Étage (0 = rez-de-chaussée ; ignoré pour une maison)",
                                min_value=0, max_value=30, value=1, step=1)
        inertie = st.selectbox("Inertie du bâtiment", cat["classe_inertie_batiment"],
                               index=defaut(cat["classe_inertie_batiment"], "Moyenne"),
                               help="Capacité du bâtiment à stocker la chaleur : "
                                    "lourde pour la pierre ou le béton, légère pour l'ossature bois.")

    st.subheader("L'isolation")
    col1, col2 = st.columns(2)
    with col1:
        murs = st.selectbox("Isolation des murs", ordonner(cat["qualite_isolation_murs"], ORDRE_QUALITE), index=1)
        menuiseries = st.selectbox("Isolation des fenêtres et portes",
                                   ordonner(cat["qualite_isolation_menuiseries"], ORDRE_QUALITE), index=1)
        enveloppe = st.selectbox("Isolation globale du logement",
                                 ordonner(cat["qualite_isolation_enveloppe"], ORDRE_QUALITE), index=1)
    with col2:
        plancher_bas = st.selectbox("Isolation du plancher bas",
                                    ordonner(cat["qualite_isolation_plancher_bas"], ORDRE_QUALITE), index=1)
        comble = st.selectbox("Isolation des combles perdus",
                              ordonner(cat["qualite_isolation_plancher_haut_comble_perdu"],
                                       ["non applicable"] + ORDRE_QUALITE), index=0,
                              help="« non applicable » s'il n'y a pas de comble perdu au-dessus du logement.")

    st.subheader("Chauffage et eau chaude")
    col1, col2 = st.columns(2)
    with col1:
        energie_chauffage = st.selectbox("Énergie du chauffage principal",
                                         cat["type_energie_principale_chauffage"],
                                         index=defaut(cat["type_energie_principale_chauffage"], "Gaz naturel"))
        emetteur = st.selectbox("Type de radiateurs / émetteurs", cat["famille_emetteur"],
                                index=defaut(cat["famille_emetteur"], "radiateur eau chaude"))
        install_chauffage = st.selectbox("Installation de chauffage (appartement)",
                                         cat["type_installation_chauffage"],
                                         index=defaut(cat["type_installation_chauffage"], "individuel"),
                                         help="Individuel : chaudière ou radiateurs propres au logement. "
                                              "Collectif : chauffage commun à l'immeuble. Ignoré pour une maison.")
    with col2:
        energie_ecs = st.selectbox("Énergie de l'eau chaude sanitaire", cat["type_energie_principale_ecs"],
                                   index=defaut(cat["type_energie_principale_ecs"], "Gaz naturel"))
        install_ecs = st.selectbox("Installation d'eau chaude (appartement)",
                                   cat["type_installation_ecs"],
                                   index=defaut(cat["type_installation_ecs"], "individuel"),
                                   help="Ignoré pour une maison.")
        solaire = st.checkbox("Le logement a un système solaire thermique")

    submit = st.form_submit_button("Estimer ma consommation", type="primary", use_container_width=True)

if submit:
    est_maison = type_batiment == "maison"
    ligne = {
        "surface_habitable_logement": surface,
        "hauteur_sous_plafond": hauteur,
        "nombre_niveau_logement": niveaux,
        "numero_etage_appartement": np.nan if est_maison else etage,   # sans objet pour une maison
        "type_batiment": type_batiment,
        "periode_construction": periode,
        "classe_inertie_batiment": inertie,
        "qualite_isolation_murs": murs,
        "qualite_isolation_menuiseries": menuiseries,
        "qualite_isolation_plancher_bas": plancher_bas,
        "qualite_isolation_plancher_haut_comble_perdu": comble,
        "qualite_isolation_enveloppe": enveloppe,
        "type_energie_principale_chauffage": energie_chauffage,
        "type_installation_chauffage": "individuel" if est_maison else install_chauffage,
        "famille_emetteur": emetteur,
        "type_energie_principale_ecs": energie_ecs,
        "type_installation_ecs": "individuel" if est_maison else install_ecs,
        "solaire_thermique": "oui" if solaire else "non",
        "nom_commune_ban": commune,
    }
    X = pd.DataFrame([ligne])[list(modele.feature_names_in_)]   # même colonnes et même ordre qu'à l'entraînement

    par_m2 = float(modele.predict(X)[0])
    total = par_m2 * surface
    marge_m2 = options["mae_m2"]
    mediane_type = options["mediane_m2_par_type"].get(type_batiment)

    st.subheader("Résultat de votre estimation")
    c1, c2, c3 = st.columns(3)
    c1.metric("Consommation par m²", f"{par_m2:,.0f} kWh/m²/an".replace(",", " "))
    c2.metric("Consommation annuelle", f"{total:,.0f} kWh/an".replace(",", " "))
    if mediane_type:
        ecart = (par_m2 / mediane_type - 1) * 100
        c3.metric(f"Médiane des {type_batiment}s du Rhône", f"{mediane_type:,.0f} kWh/m²/an".replace(",", " "),
                  delta=f"{ecart:+.0f} % pour votre logement", delta_color="inverse")

    bas, haut, marge = (f"{v:,.0f}".replace(",", " ") for v in (max(par_m2 - marge_m2, 0), par_m2 + marge_m2, marge_m2))
    st.info(f"Fourchette indicative : entre {bas} et {haut} kWh/m²/an "
            f"(± {marge} kWh/m²/an, l'erreur moyenne du modèle sur des logements qu'il n'a jamais vus).")

    with st.expander("Comment lire ce résultat ?"):
        st.write(
            "- Il s'agit d'une consommation **théorique** (méthode du DPE), pas de votre facture réelle : "
            "elle dépend de la façon dont vous chauffez et vivez.\n"
            f"- Le modèle explique environ {options['r2'] * 100:.0f} % des écarts de consommation entre logements "
            "à partir de ces informations. Les détails techniques d'un diagnostic (rendement exact de la chaudière, "
            "ponts thermiques, orientation...) ne sont pas pris en compte.\n"
            "- L'étiquette DPE n'est pas utilisée pour calculer cette estimation.")