import streamlit as st

from obs_sante import analysis
from obs_sante.config import INDICATORS, SOURCE_NOTE
from obs_sante.dashboard import require_data

st.set_page_config(page_title="Comparaison", page_icon="⚖️", layout="wide")
st.title("⚖️ Comparaison entre pays")

df = require_data()
tous = sorted(df["pays"].unique())
pays = st.multiselect("Pays", tous, default=tous[:3])
if not pays:
    st.stop()

lignes = []
for code, m in INDICATORS.items():
    last = analysis.latest(df, code)
    last = last[last["pays"].isin(pays)]
    ligne = {"Indicateur": f"{m['label']} ({m['unit']})"}
    for _, r in last.iterrows():
        ligne[r["pays"]] = f"{r['valeur']:.1f} ({r['annee']})"
    lignes.append(ligne)
st.dataframe(lignes, hide_index=True, width="stretch")

st.subheader("Évolution sur une période")
code = st.selectbox("Indicateur", list(INDICATORS), format_func=lambda c: INDICATORS[c]["label"])
annees = sorted(df[df["indicateur"] == code]["annee"].unique().tolist())
if len(annees) >= 2:
    debut, fin = st.select_slider("Période", annees, value=(annees[0], annees[-1]))
    evo = analysis.evolution(df, code, debut, fin)
    st.dataframe(evo[evo["pays"].isin(pays)].round(1), hide_index=True, width="stretch")
st.caption(SOURCE_NOTE)
