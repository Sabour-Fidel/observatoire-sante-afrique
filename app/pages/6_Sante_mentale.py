import streamlit as st

from obs_sante.dashboard import render_theme

st.set_page_config(page_title="Santé mentale", page_icon="🧠", layout="wide")
st.title("🧠 Santé mentale")
st.caption(
    "Les indicateurs de ressources (psychiatres, infirmiers, psychologues) viennent "
    "d'enquêtes de l'OMS : peu d'années disponibles, surtout 2013-2017."
)
render_theme("Santé mentale")
