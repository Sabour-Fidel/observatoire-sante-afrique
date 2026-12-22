import streamlit as st

from obs_sante.dashboard import render_theme

st.set_page_config(page_title="Paludisme", page_icon="🦟", layout="wide")
st.markdown(
    """
    <style>
    h1 {
        color: #FFFFFF;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🦟 Paludisme")
st.title("🦟 Paludisme")
render_theme("Paludisme")
