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

# Codes d'indicateurs de l'OMS (Global Health Observatory), vérifiés avec le catalogue
# docs/catalogue_indicateurs_gho.csv (python -m obs_sante.catalogue).
INDICATORS = {
    # --- Paludisme ---
    "MALARIA_EST_INCIDENCE": {
        "label": "Incidence estimée du paludisme", "unit": "pour 1 000 pers. à risque",
        "theme": "Paludisme", "higher_is_better": False,
    },
    "MALARIA_EST_DEATHS": {
        "label": "Décès estimés dus au paludisme", "unit": "décès",
        "theme": "Paludisme", "higher_is_better": False,
    },
    # --- Vaccination (couverture des enfants d'un an, sauf mention) ---
    "WHS4_100": {
        "label": "DTC3 (diphtérie, tétanos, coqueluche), 3e dose", "unit": "%",
        "theme": "Vaccination", "higher_is_better": True, "percent": True,
    },
    "VACCINECOVERAGE_DTP1": {
        "label": "DTC1, 1re dose", "unit": "%",
        "theme": "Vaccination", "higher_is_better": True, "percent": True,
    },
    "WHS8_110": {
        "label": "Rougeole, 1re dose (MCV1)", "unit": "%",
        "theme": "Vaccination", "higher_is_better": True, "percent": True,
    },
    "MCV2": {
        "label": "Rougeole, 2e dose (MCV2)", "unit": "%",
        "theme": "Vaccination", "higher_is_better": True, "percent": True,
    },
    "WHS4_117": {
        "label": "Hépatite B, 3e dose (HepB3)", "unit": "%",
        "theme": "Vaccination", "higher_is_better": True, "percent": True,
    },
    "WHS4_129": {
        "label": "Haemophilus influenzae b, 3e dose (Hib3)", "unit": "%",
        "theme": "Vaccination", "higher_is_better": True, "percent": True,
    },
    "PCV3": {
        "label": "Pneumocoque conjugué (PCV, 2e ou 3e dose)", "unit": "%",
        "theme": "Vaccination", "higher_is_better": True, "percent": True,
    },
    "ROTAC": {
        "label": "Rotavirus, schéma complet", "unit": "%",
        "theme": "Vaccination", "higher_is_better": True, "percent": True,
    },
    "WHS4_543": {
        "label": "BCG (tuberculose)", "unit": "%",
        "theme": "Vaccination", "higher_is_better": True, "percent": True,
    },
    "VACCINECOVERAGE_YFV": {
        "label": "Fièvre jaune", "unit": "%",
        "theme": "Vaccination", "higher_is_better": True, "percent": True,
    },
    "VACCINECOVERAGE_MENA_C": {
        "label": "Méningocoque A conjugué (MenA)", "unit": "%",
        "theme": "Vaccination", "higher_is_better": True, "percent": True,
    },
    "SDGHPVRECEIVED": {
        "label": "HPV (filles de 9 à 14 ans)", "unit": "%",
        "theme": "Vaccination", "higher_is_better": True, "percent": True,
    },
    "WHS4_128": {
        "label": "Nouveaux-nés protégés contre le tétanos néonatal", "unit": "%",
        "theme": "Vaccination", "higher_is_better": True, "percent": True,
    },
    # --- Maladies évitables par la vaccination (cas notifiés) ---
    "WHS3_62": {
        "label": "Rougeole : cas notifiés", "unit": "cas",
        "theme": "Maladies évitables", "higher_is_better": False,
    },
    "WHS3_56": {
        "label": "Tétanos néonatal : cas notifiés", "unit": "cas",
        "theme": "Maladies évitables", "higher_is_better": False,
    },
    "WHS3_50": {
        "label": "Fièvre jaune : cas notifiés", "unit": "cas",
        "theme": "Maladies évitables", "higher_is_better": False,
    },
    # --- Mortalité ---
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
    # --- Violence ---
    "VIOLENCE_HOMICIDERATE": {
        "label": "Taux d'homicides", "unit": "pour 100 000 hab.",
        "theme": "Violence", "higher_is_better": False,
    },
    "CHILDVIOL": {
        "label": "Enfants de 1 à 17 ans subissant châtiments physiques ou agression psychologique",
        "unit": "% (dernier mois)",
        "theme": "Violence", "higher_is_better": False, "percent": True,
    },
    # --- Catastrophes naturelles ---
    "SDGDISASTER": {
        "label": "Mortalité moyenne due aux catastrophes naturelles", "unit": "pour 100 000 hab.",
        "theme": "Catastrophes", "higher_is_better": False,
    },
    # --- Santé mentale ---
    "MH_12": {
        "label": "Taux de suicide standardisé par âge", "unit": "pour 100 000 hab.",
        "theme": "Santé mentale", "higher_is_better": False,
    },
    "GDO_q35": {
        "label": "Prévalence estimée de la dépression", "unit": "%",
        "theme": "Santé mentale", "higher_is_better": False, "percent": True,
    },
    "MH_6": {
        "label": "Psychiatres", "unit": "pour 100 000 hab.",
        "theme": "Santé mentale", "higher_is_better": True,
    },
    "MH_7": {
        "label": "Infirmiers en santé mentale", "unit": "pour 100 000 hab.",
        "theme": "Santé mentale", "higher_is_better": True,
    },
    "MH_9": {
        "label": "Psychologues en santé mentale", "unit": "pour 100 000 hab.",
        "theme": "Santé mentale", "higher_is_better": True,
    },
}

THEMES = sorted({m["theme"] for m in INDICATORS.values()})

PERCENT_INDICATORS = [k for k, v in INDICATORS.items() if v.get("percent")]
SOURCE_NOTE = (
    "Source : OMS, Global Health Observatory "
    "(estimations modélisées et données déclarées)."
)
