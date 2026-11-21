import streamlit as st

st.set_page_config(
    page_title="DPE Insights",
    page_icon="🏠",
    layout="wide"
)


pages = [
    st.Page("accueil.py", title = "Accueil"),
    st.Page("contexte.py", title = "Contexte"),
    st.Page("statistiques.py", title = "Statistiques")
]
pg = st.navigation(pages)

pg.run()
