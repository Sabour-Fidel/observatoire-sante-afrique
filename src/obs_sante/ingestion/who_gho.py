"""Téléchargement des indicateurs depuis l'API OData du Global Health Observatory (OMS)."""
import logging

import pandas as pd
import requests

from obs_sante.config import GHO_API

log = logging.getLogger(__name__)


def build_filter(countries: list[str]) -> str:
    pays = " or ".join(f"SpatialDim eq '{c}'" for c in countries)
    return f"SpatialDimType eq 'COUNTRY' and ({pays})"


def fetch_indicator(code: str, countries: list[str], timeout: int = 60) -> pd.DataFrame:
    """Retourne les observations brutes d'un indicateur pour la liste de pays."""
    url = f"{GHO_API}/{code}"
    resp = requests.get(url, params={"$filter": build_filter(countries)}, timeout=timeout)
    resp.raise_for_status()
    df = pd.DataFrame(resp.json().get("value", []))
    df["IndicatorCode"] = code
    log.info("%s : %d lignes", code, len(df))
    return df
