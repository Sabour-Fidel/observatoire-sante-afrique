"""Composants Streamlit partagés entre les pages."""
import json

import pandas as pd
import plotly.express as px
import streamlit as st

from obs_sante import analysis
from obs_sante.config import INDICATORS, METADATA_FILE, PROCESSED_FILE, SOURCE_NOTE


@st.cache_data
def load_data():
    if not PROCESSED_FILE.exists():
        return None
    return pd.read_parquet(PROCESSED_FILE)


def load_metadata() -> dict:
    if METADATA_FILE.exists():
        return json.loads(METADATA_FILE.read_text(encoding="utf-8"))
    return {}


def require_data() -> pd.DataFrame:
    df = load_data()
    if df is None or df.empty:
        st.warning("Aucune donnée disponible. Lancez d'abord : `python -m obs_sante.pipeline`")
        st.stop()
    return df


def render_indicator(df: pd.DataFrame, code: str) -> None:
    meta = INDICATORS[code]
    st.subheader(meta["label"])
    st.caption(f"Unité : {meta['unit']}")
    d = df[df["indicateur"] == code]
    if d.empty:
        st.info("Indicateur non disponible dans les données actuelles.")
        return

    annees = sorted(d["annee"].unique().tolist())
    if len(annees) > 1:
        annee = st.select_slider("Année", annees, value=annees[-1], key=f"an_{code}")
    else:
        annee = annees[0]
        st.info(f"Une seule année disponible pour cet indicateur : {annee}.")
    da = d[d["annee"] == annee]
    echelle = "Greens" if meta["higher_is_better"] else "Reds"

    col_carte, col_table = st.columns([3, 2])
    with col_carte:
        fig = px.choropleth(
            da, locations="iso3", color="valeur", hover_name="pays", scope="africa",
            color_continuous_scale=echelle, labels={"valeur": meta["unit"]},
        )
        fig.update_layout(margin={"l": 0, "r": 0, "t": 0, "b": 0}, height=420)
        st.plotly_chart(fig, width="stretch")
    with col_table:
        tri = da.sort_values("valeur", ascending=meta["higher_is_better"])
        st.dataframe(tri[["pays", "valeur"]], hide_index=True, width="stretch")

    dernier = analysis.latest(df, code)
    defaut = dernier["pays"].head(3).tolist()
    pays = st.multiselect(
        "Pays à comparer", sorted(d["pays"].unique()), default=defaut, key=f"p_{code}"
    )
    mediane = analysis.mediane_regionale(df, code).assign(pays="Médiane régionale")
    serie = pd.concat([d[d["pays"].isin(pays)], mediane], ignore_index=True)
    fig2 = px.line(serie, x="annee", y="valeur", color="pays", markers=True,
                   labels={"annee": "Année", "valeur": meta["unit"], "pays": "Pays"})
    st.plotly_chart(fig2, width="stretch")
    st.caption(SOURCE_NOTE)


def render_theme(*themes: str) -> None:
    """Affiche les indicateurs d'un ou plusieurs thèmes.

    Jusqu'à 2 indicateurs : tous à la suite. Au-delà : une liste déroulante, pour que
    la page reste légère (une seule carte calculée à la fois).
    """
    df = require_data()
    codes = [c for c, m in INDICATORS.items() if m["theme"] in themes]
    if len(codes) <= 2:
        for i, code in enumerate(codes):
            if i:
                st.divider()
            render_indicator(df, code)
        return

    def etiquette(code: str) -> str:
        meta = INDICATORS[code]
        prefixe = f"{meta['theme']} · " if len(themes) > 1 else ""
        return prefixe + meta["label"]

    code = st.selectbox("Indicateur", codes, format_func=etiquette, key=f"sel_{'_'.join(themes)}")
    render_indicator(df, code)
