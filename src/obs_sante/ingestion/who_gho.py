"""Téléchargement des indicateurs depuis l'API OData du Global Health Observatory (OMS)."""
import logging
from urllib.parse import quote

import pandas as pd
import requests

from obs_sante.config import GHO_API

log = logging.getLogger(__name__)

# Filtre simple : le serveur refuse les longues chaînes de conditions « or ».
# Les espaces sont encodés en %20 (et non en « + », mal interprété par l'API).
COUNTRY_FILTER = "$filter=" + quote("SpatialDimType eq 'COUNTRY'", safe="'")


def _get_json(url: str, timeout: int) -> dict:
    resp = requests.get(url, timeout=timeout, headers={"Accept": "application/json"})
    resp.raise_for_status()
    return resp.json()


def _fetch_all_pages(url: str, timeout: int) -> list[dict]:
    """Suit les liens de pagination OData éventuels."""
    rows: list[dict] = []
    while url:
        payload = _get_json(url, timeout)
        rows.extend(payload.get("value", []))
        url = payload.get("@odata.nextLink")
    return rows


def fetch_indicator(code: str, countries: list[str], timeout: int = 120) -> pd.DataFrame:
    """Retourne les observations brutes d'un indicateur, limitées à la liste de pays."""
    base = f"{GHO_API}/{code}"
    try:
        rows = _fetch_all_pages(f"{base}?{COUNTRY_FILTER}", timeout)
    except requests.HTTPError as exc:
        if exc.response is None or exc.response.status_code != 400:
            raise
        log.warning("%s : filtre refusé par l'API, téléchargement sans filtre", code)
        rows = _fetch_all_pages(base, timeout)

    df = pd.DataFrame(rows)
    if "SpatialDim" in df:
        df = df[df["SpatialDim"].isin(countries)].reset_index(drop=True)
    df["IndicatorCode"] = code
    log.info("%s : %d lignes pour les pays suivis", code, len(df))
    return df
