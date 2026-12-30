"""Exploration du catalogue d'indicateurs du GHO (OMS) pour choisir les nouveaux indicateurs.

Usage : python -m obs_sante.catalogue                 (liste + profil de chaque candidat)
        python -m obs_sante.catalogue --sans-profil   (liste seule, plus rapide)

Produit docs/catalogue_indicateurs_gho.csv
"""
import argparse
import logging
import time

import pandas as pd
import requests

from obs_sante.config import COUNTRIES, GHO_API, ROOT
from obs_sante.ingestion.who_gho import fetch_indicator
from obs_sante.transform.clean import TOTAL_CODES

log = logging.getLogger("obs_sante.catalogue")

OUTPUT = ROOT / "docs" / "catalogue_indicateurs_gho.csv"

# Mots-clés (anglais, comme dans le GHO) par thème. Un indicateur n'est rangé que
# dans le premier thème qui le concerne.
THEMES = {
    "Violence": ["violence", "homicide", "abuse", "maltreatment", "punishment", "injur"],
    "Santé mentale": ["suicide", "mental", "depress", "psychiatr", "psycholog", "anxiety"],
    "Vaccination": [
        "immunization", "vaccin", "bcg", "measles", "dtp", "polio", "hpv", "rotavirus",
        "pneumococcal", "hepatitis b", "hib", "yellow fever", "meningococcal", "tetanus",
    ],
    "Catastrophes": ["disaster", "flood", "earthquake", "cyclone", "drought", "emergenc"],
}

COLUMNS = [
    "theme", "code", "nom", "pays_couverts", "annee_min", "annee_max",
    "n_lignes", "dim1_valeurs", "utilisable_en_l_etat", "remarque",
]


def list_indicators(timeout: int = 120) -> pd.DataFrame:
    """Télécharge la liste complète des indicateurs (code + nom)."""
    url, rows = f"{GHO_API}/Indicator", []
    while url:
        resp = requests.get(url, timeout=timeout, headers={"Accept": "application/json"})
        resp.raise_for_status()
        payload = resp.json()
        rows.extend(payload.get("value", []))
        url = payload.get("@odata.nextLink")
    return pd.DataFrame(rows)[["IndicatorCode", "IndicatorName"]]


def find_candidates(indicators: pd.DataFrame, themes: dict | None = None) -> pd.DataFrame:
    """Range les indicateurs par thème d'après les mots-clés (insensible à la casse)."""
    themes = themes or THEMES
    names = indicators["IndicatorName"].fillna("").str.lower()
    assigned = pd.Series(False, index=indicators.index)
    parts = []
    for theme, keywords in themes.items():
        mask = pd.Series(False, index=indicators.index)
        for kw in keywords:
            mask |= names.str.contains(kw.lower(), regex=False)
        mask &= ~assigned
        parts.append(indicators[mask].assign(theme=theme))
        assigned |= mask
    out = pd.concat(parts, ignore_index=True)
    out = out.rename(columns={"IndicatorCode": "code", "IndicatorName": "nom"})
    return out[["theme", "code", "nom"]].sort_values(["theme", "code"]).reset_index(drop=True)


def profile_indicator(code: str) -> dict:
    """Résume la couverture d'un indicateur pour nos pays, avec les règles de clean_gho."""
    empty = {"pays_couverts": 0, "annee_min": None, "annee_max": None, "n_lignes": 0,
             "dim1_valeurs": "", "utilisable_en_l_etat": False, "remarque": ""}
    df = fetch_indicator(code, list(COUNTRIES))
    if df.empty or "SpatialDim" not in df:
        return {**empty, "remarque": "aucune donnée pour les pays suivis"}

    dim1 = df["Dim1"] if "Dim1" in df else pd.Series(index=df.index, dtype=object)
    dim2 = df["Dim2"] if "Dim2" in df else pd.Series(index=df.index, dtype=object)
    gardees = df[(dim1.isna() | dim1.isin(TOTAL_CODES)) & dim2.isna()]
    valeurs_dim1 = sorted(dim1.dropna().unique().tolist())[:6]
    if gardees.empty:
        return {**empty, "dim1_valeurs": "|".join(valeurs_dim1),
                "remarque": "aucune ligne « total » : adapter clean_gho"}

    annees = pd.to_numeric(gardees["TimeDim"], errors="coerce")
    return {
        "pays_couverts": int(gardees["SpatialDim"].nunique()),
        "annee_min": int(annees.min()), "annee_max": int(annees.max()),
        "n_lignes": len(gardees),
        "dim1_valeurs": "|".join(valeurs_dim1),
        "utilisable_en_l_etat": True,
        "remarque": "",
    }


def build_catalogue(profile: bool = True, limit: int | None = None) -> pd.DataFrame:
    candidats = find_candidates(list_indicators())
    log.info("%d indicateurs candidats", len(candidats))
    if limit:
        candidats = candidats.head(limit)
    rows = []
    for i, c in enumerate(candidats.itertuples(index=False), start=1):
        row = {"theme": c.theme, "code": c.code, "nom": c.nom}
        if profile:
            try:
                row.update(profile_indicator(c.code))
            except requests.RequestException as exc:
                row["remarque"] = f"erreur réseau : {exc}"
            time.sleep(0.2)
            if i % 20 == 0:
                log.info("%d / %d profilés", i, len(candidats))
        rows.append(row)
    df = pd.DataFrame(rows).reindex(columns=COLUMNS)
    df["_u"] = df["utilisable_en_l_etat"].fillna(False).astype(bool)
    df = df.sort_values(["theme", "_u", "pays_couverts"], ascending=[True, False, False])
    return df.drop(columns="_u").reset_index(drop=True)


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sans-profil", action="store_true", help="liste seule, sans couverture")
    parser.add_argument("--limite", type=int, help="limiter le nombre d'indicateurs profilés")
    args = parser.parse_args(argv)

    df = build_catalogue(profile=not args.sans_profil, limit=args.limite)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT, index=False, encoding="utf-8")
    for theme, n in df.groupby("theme")["code"].count().items():
        log.info("%s : %d indicateurs", theme, n)
    log.info("Catalogue écrit dans %s", OUTPUT)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    main()
