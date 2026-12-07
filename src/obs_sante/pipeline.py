"""Pipeline complet : ingestion -> nettoyage -> validation -> export Parquet.

Usage : python -m obs_sante.pipeline
"""
import json
import logging
from datetime import datetime, timezone

import pandas as pd
import requests

from obs_sante.config import (
    COUNTRIES,
    DATA_PROCESSED,
    DATA_RAW,
    INDICATORS,
    METADATA_FILE,
    PROCESSED_FILE,
)
from obs_sante.ingestion.who_gho import fetch_indicator
from obs_sante.transform.clean import clean_gho
from obs_sante.validation.schemas import validate

log = logging.getLogger("obs_sante")


def run(indicators=None, countries=None) -> pd.DataFrame:
    indicators = indicators or list(INDICATORS)
    countries = countries or list(COUNTRIES)
    frames, erreurs = [], []
    for code in indicators:
        try:
            frames.append(fetch_indicator(code, countries))
        except requests.RequestException as exc:
            log.error("Échec pour %s : %s", code, exc)
            erreurs.append(code)
    if not frames:
        raise RuntimeError("Aucun indicateur n'a pu être téléchargé.")

    raw = pd.concat(frames, ignore_index=True)
    DATA_RAW.mkdir(parents=True, exist_ok=True)
    raw.to_csv(DATA_RAW / "gho_raw.csv", index=False)

    clean = validate(clean_gho(raw))
    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    clean.to_parquet(PROCESSED_FILE, index=False)
    METADATA_FILE.write_text(json.dumps({
        "mise_a_jour": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "lignes": len(clean),
        "indicateurs": sorted(clean["indicateur"].unique().tolist()),
        "echecs": erreurs,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    log.info("%d lignes écrites dans %s", len(clean), PROCESSED_FILE)
    return clean


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    run()
