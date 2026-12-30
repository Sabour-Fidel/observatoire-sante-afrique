import streamlit as st

from obs_sante.dashboard import render_theme

st.set_page_config(page_title="Mortalité", page_icon="👶", layout="wide")
st.title("👶 Mortalité et espérance de vie")
render_theme("Mortalité", "Contexte")
