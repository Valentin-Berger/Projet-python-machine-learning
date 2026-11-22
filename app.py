import streamlit as st

st.set_page_config(
    page_title="DPE Insights",
    page_icon="🏠",
    layout="wide"
)


pages = [
    st.Page("app/accueil.py", title = "Accueil"),
    st.Page("app/contexte.py", title = "Contexte"),
    st.Page("app/statistiques.py", title = "Statistiques"),
    st.Page("app/estimation.py", title = "Estimez votre DPE")
]
pg = st.navigation(pages)

pg.run()
