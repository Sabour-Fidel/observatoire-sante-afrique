"""Fonctions d'analyse réutilisées par le tableau de bord et les notebooks."""
import numpy as np
import pandas as pd


def latest(df: pd.DataFrame, indicateur: str) -> pd.DataFrame:
    """Dernière valeur disponible par pays pour un indicateur."""
    d = df[df["indicateur"] == indicateur]
    if d.empty:
        return d
    idx = d.groupby("iso3")["annee"].idxmax()
    return d.loc[idx].sort_values("valeur", ascending=False).reset_index(drop=True)


def evolution(df: pd.DataFrame, indicateur: str, debut: int, fin: int) -> pd.DataFrame:
    """Variation en % entre deux années, par pays."""
    d = df[(df["indicateur"] == indicateur) & df["annee"].isin([debut, fin])]
    p = d.pivot_table(index=["iso3", "pays"], columns="annee", values="valeur")
    if debut not in p.columns or fin not in p.columns:
        return pd.DataFrame(columns=["iso3", "pays", "debut", "fin", "variation_pct"])
    p = p.dropna(subset=[debut, fin]).reset_index()
    out = p.rename(columns={debut: "debut", fin: "fin"})[["iso3", "pays", "debut", "fin"]]
    out.columns.name = None
    out["variation_pct"] = np.where(
        out["debut"] != 0, (out["fin"] - out["debut"]) / out["debut"] * 100, np.nan
    )
    return out.sort_values("variation_pct").reset_index(drop=True)


def mediane_regionale(df: pd.DataFrame, indicateur: str) -> pd.DataFrame:
    """Médiane des pays suivis, année par année."""
    d = df[df["indicateur"] == indicateur]
    return d.groupby("annee", as_index=False)["valeur"].median()
