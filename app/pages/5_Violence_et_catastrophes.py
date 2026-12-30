import streamlit as st

from obs_sante.dashboard import render_theme

st.set_page_config(page_title="Violence et catastrophes", page_icon="🛡️", layout="wide")
st.title("🛡️ Violence et catastrophes naturelles")
render_theme("Violence", "Catastrophes")
