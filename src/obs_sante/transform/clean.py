"""Nettoyage et harmonisation des données brutes du GHO."""
import numpy as np
import pandas as pd

from obs_sante.config import COUNTRIES

# Valeurs de désagrégation correspondant au total (deux sexes, toutes zones)
TOTAL_CODES = {"SEX_BTSX", "BTSX", "RESIDENCEAREATYPE_TOTL", "TOTL"}

COLUMNS = ["indicateur", "iso3", "pays", "annee", "valeur", "borne_basse", "borne_haute"]


def clean_gho(raw: pd.DataFrame) -> pd.DataFrame:
    """Garde les totaux nationaux, renomme les colonnes, retire doublons et valeurs manquantes."""
    df = raw.copy()
    for col in ["Dim1", "Dim2", "Low", "High"]:
        if col not in df:
            df[col] = np.nan

    df = df[df["Dim1"].isna() | df["Dim1"].isin(TOTAL_CODES)]
    df = df[df["Dim2"].isna()]

    df = df.rename(columns={
        "IndicatorCode": "indicateur", "SpatialDim": "iso3", "TimeDim": "annee",
        "NumericValue": "valeur", "Low": "borne_basse", "High": "borne_haute",
    })
    df = df[df["iso3"].isin(COUNTRIES)].dropna(subset=["valeur", "annee"])
    df["pays"] = df["iso3"].map(COUNTRIES)
    df["annee"] = df["annee"].astype("int64")
    for col in ["valeur", "borne_basse", "borne_haute"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").astype("float64")

    df = df.drop_duplicates(subset=["indicateur", "iso3", "annee"], keep="first")
    return df[COLUMNS].sort_values(["indicateur", "iso3", "annee"]).reset_index(drop=True)
