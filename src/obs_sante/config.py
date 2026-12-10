"""Configuration centrale : chemins, pays et indicateurs suivis."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
PROCESSED_FILE = DATA_PROCESSED / "indicateurs.parquet"
METADATA_FILE = DATA_PROCESSED / "metadata.json"

GHO_API = "https://ghoapi.azureedge.net/api"

# Afrique subsaharienne francophone (codes ISO 3166-1 alpha-3)
COUNTRIES = {
    "BEN": "Bénin", "BFA": "Burkina Faso", "BDI": "Burundi", "CMR": "Cameroun",
    "CAF": "Centrafrique", "TCD": "Tchad", "COM": "Comores", "COG": "Congo",
    "COD": "RD Congo", "CIV": "Côte d'Ivoire", "DJI": "Djibouti", "GAB": "Gabon",
    "GNQ": "Guinée équatoriale", "GIN": "Guinée", "MDG": "Madagascar", "MLI": "Mali",
    "MRT": "Mauritanie", "NER": "Niger", "RWA": "Rwanda", "SEN": "Sénégal", "TGO": "Togo",
}

# Codes d'indicateurs de l'OMS (Global Health Observatory)
INDICATORS = {
    "MALARIA_EST_INCIDENCE": {
        "label": "Incidence estimée du paludisme", "unit": "pour 1 000 pers. à risque",
        "theme": "Paludisme", "higher_is_better": False,
    },
    "MALARIA_EST_DEATHS": {
        "label": "Décès estimés dus au paludisme", "unit": "décès",
        "theme": "Paludisme", "higher_is_better": False,
    },
    "WHS4_100": {
        "label": "Couverture vaccinale DTC3 (enfants d'un an)", "unit": "%",
        "theme": "Vaccination", "higher_is_better": True, "percent": True,
    },
    "WHS8_110": {
        "label": "Couverture vaccinale rougeole, 1re dose (enfants d'un an)", "unit": "%",
        "theme": "Vaccination", "higher_is_better": True, "percent": True,
    },
    "MDG_0000000026": {
        "label": "Ratio de mortalité maternelle", "unit": "pour 100 000 naissances vivantes",
        "theme": "Mortalité", "higher_is_better": False,
    },
    "MDG_0000000007": {
        "label": "Mortalité des moins de 5 ans", "unit": "pour 1 000 naissances vivantes",
        "theme": "Mortalité", "higher_is_better": False,
    },
    "WHOSIS_000003": {
        "label": "Mortalité néonatale", "unit": "pour 1 000 naissances vivantes",
        "theme": "Mortalité", "higher_is_better": False,
    },
    "WHOSIS_000001": {
        "label": "Espérance de vie à la naissance", "unit": "années",
        "theme": "Contexte", "higher_is_better": True,
    },
}

PERCENT_INDICATORS = [k for k, v in INDICATORS.items() if v.get("percent")]
SOURCE_NOTE = (
    "Source : OMS, Global Health Observatory "
    "(estimations modélisées et données déclarées)."
)
