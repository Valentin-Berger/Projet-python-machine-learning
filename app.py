import streamlit as st
import os
import base64

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(ROOT_DIR, "img")

st.set_page_config(
    page_title="DPE Insight",
    page_icon="🏠",
    layout="wide"
)

path = os.path.join(IMG_DIR,"DPE Insight logo.png")

with open(path, "rb") as f:
    logo = base64.b64encode(f.read()).decode()

st.logo(
    path,
    size="medium"
)

st.markdown("""
    <style>
        /* Centrer le logo dans la sidebar */
        [data-testid="stSidebarHeader"] img {
            display: block;
            margin: 20;
            width:100px;
            max-width: 90%;
            height: auto;
            padding:5px;
            object-fit: contain;
            border-radius:8px
        }
    </style>
""", unsafe_allow_html=True)

pages = [
    st.Page("app/accueil.py", title = "Accueil"),
    st.Page("app/contexte.py", title = "Contexte"),
    st.Page("app/statistiques.py", title = "Statistiques"),
    st.Page("app/estimation.py", title = "Estimer votre DPE"),
    st.Page("app/consommation.py", title = "Estimer votre consommation")
]
pg = st.navigation(pages)

pg.run()
