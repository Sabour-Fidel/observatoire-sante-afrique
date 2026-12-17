import streamlit as st

from obs_sante import analysis
from obs_sante.config import COUNTRIES, INDICATORS, SOURCE_NOTE
from obs_sante.dashboard import load_metadata, require_data

st.set_page_config(page_title="lamana | Observatoire des données de santé publique", page_icon="🩺", layout="wide")

# Identité visuelle de lamana
st.markdown(
    """
    <div style="
        display: flex;
        align-items: center;
        gap: 18px;
        padding: 15px 0 20px 0;
    ">
        <div style="
            background-color: #17365D;
            color: white;
            width: 75px;
            height: 75px;
            border-radius: 16px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 38px;
            flex-shrink: 0;
        ">
            👥
        </div>

        <div>
            <h1 style="
                color: #17365D;
                font-size: 42px;
                margin: 0;
                line-height: 1.2;
            ">
                lamana
            </h1>

            <p style="
                color: #52677F;
                font-size: 18px;
                margin: 4px 0;
            ">
                Observatoire des données de santé publique
            </p>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


st.markdown(
    "Suivi d'indicateurs clés de santé publique dans les "
    f"**{len(COUNTRIES)} pays d'Afrique subsaharienne francophone** : paludisme, "
    "vaccination, mortalité maternelle et infantile. Utilisez le menu de gauche pour explorer."
)

df = require_data()
meta = load_metadata()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Pays", df["iso3"].nunique())
c2.metric("Indicateurs", df["indicateur"].nunique())
c3.metric("Période", f"{df['annee'].min()}–{df['annee'].max()}")
c4.metric("Mise à jour", meta.get("mise_a_jour", "—")[:10])

st.subheader("Vue d'ensemble : dernière valeur disponible")
rows = []
for code, m in INDICATORS.items():
    last = analysis.latest(df, code)
    if last.empty:
        continue
    meilleur = last.iloc[-1] if not m["higher_is_better"] else last.iloc[0]
    pire = last.iloc[0] if not m["higher_is_better"] else last.iloc[-1]
    rows.append({
        "Indicateur": m["label"], "Unité": m["unit"],
        "Médiane": round(last["valeur"].median(), 1),
        "Meilleur": f"{meilleur['pays']} ({meilleur['valeur']:.1f})",
        "Plus en difficulté": f"{pire['pays']} ({pire['valeur']:.1f})",
    })
st.dataframe(rows, hide_index=True, width="stretch")
st.caption(SOURCE_NOTE + " Les années les plus récentes peuvent différer d'un pays à l'autre.")
