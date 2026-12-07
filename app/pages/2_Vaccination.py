import streamlit as st

from obs_sante.dashboard import render_theme

st.set_page_config(page_title="Vaccination", page_icon="💉", layout="wide")
st.title("💉 Vaccination")
render_theme("Vaccination")
