"""Configuration centrale : chemins, pays et indicateurs suivis."""  # Description générale du module
from pathlib import Path  # Fournit la classe pour manipuler les chemins du système de fichiers

ROOT = Path(__file__).resolve().parents[2]  # Définit la racine du projet à partir de ce fichier
DATA_RAW = ROOT / "data" / "raw"  # Définit le dossier contenant les données brutes
DATA_PROCESSED = ROOT / "data" / "processed"  # Définit le dossier contenant les données traitées
PROCESSED_FILE = DATA_PROCESSED / "indicateurs.parquet"  # Définit le fichier Parquet des indicateurs traités
METADATA_FILE = DATA_PROCESSED / "metadata.json"  # Définit le fichier JSON contenant les métadonnées

GHO_API = "https://ghoapi.azureedge.net/api"  # Définit l'adresse de base de l'API OMS GHO

# Afrique subsaharienne francophone (codes ISO 3166-1 alpha-3)
COUNTRIES = {  # Dictionnaire associant les codes pays ISO aux noms français
    "BEN": "Bénin", "BFA": "Burkina Faso", "BDI": "Burundi", "CMR": "Cameroun",  # Pays du groupe 1
    "CAF": "Centrafrique", "TCD": "Tchad", "COM": "Comores", "COG": "Congo",  # Pays du groupe 2
    "COD": "RD Congo", "CIV": "Côte d'Ivoire", "DJI": "Djibouti", "GAB": "Gabon",  # Pays du groupe 3
    "GNQ": "Guinée équatoriale", "GIN": "Guinée", "MDG": "Madagascar", "MLI": "Mali",  # Pays du groupe 4
    "MRT": "Mauritanie", "NER": "Niger", "RWA": "Rwanda", "SEN": "Sénégal", "TGO": "Togo",  # Pays du groupe 5
}  # Fin du dictionnaire des pays suivis

# Codes d'indicateurs de l'OMS (Global Health Observatory)
INDICATORS = {  # Dictionnaire contenant la configuration des indicateurs suivis
    "MALARIA_EST_INCIDENCE": {  # Code OMS de l'incidence estimée du paludisme
        "label": "Incidence estimée du paludisme", "unit": "pour 1 000 pers. à risque",  # Nom et unité de l'indicateur
        "theme": "Paludisme", "higher_is_better": False,  # Thème et interprétation selon que la valeur est élevée
    },  # Fin de la configuration de l'incidence du paludisme
    "MALARIA_EST_DEATHS": {  # Code OMS des décès estimés dus au paludisme
        "label": "Décès estimés dus au paludisme", "unit": "décès",  # Nom et unité de l'indicateur
        "theme": "Paludisme", "higher_is_better": False,  # Thème et indication qu'une valeur faible est préférable
    },  # Fin de la configuration des décès dus au paludisme
    "WHS4_100": {  # Code OMS de la couverture vaccinale DTC3
        "label": "Couverture vaccinale DTC3 (enfants d'un an)", "unit": "%",  # Nom et unité de l'indicateur
        "theme": "Vaccination", "higher_is_better": True, "percent": True,  # Thème, orientation positive et format en pourcentage
    },  # Fin de la configuration de la couverture DTC3
    "WHS8_110": {  # Code OMS de la couverture vaccinale contre la rougeole
        "label": "Couverture vaccinale rougeole, 1re dose (enfants d'un an)", "unit": "%",  # Nom et unité de l'indicateur
        "theme": "Vaccination", "higher_is_better": True, "percent": True,  # Thème, orientation positive et format en pourcentage
    },  # Fin de la configuration de la couverture contre la rougeole
    "MDG_0000000026": {  # Code OMS du ratio de mortalité maternelle
        "label": "Ratio de mortalité maternelle", "unit": "pour 100 000 naissances vivantes",  # Nom et unité de l'indicateur
        "theme": "Mortalité", "higher_is_better": False,  # Thème et indication qu'une valeur faible est préférable
    },  # Fin de la configuration du ratio de mortalité maternelle
    "MDG_0000000007": {  # Code OMS de la mortalité des moins de 5 ans
        "label": "Mortalité des moins de 5 ans", "unit": "pour 1 000 naissances vivantes",  # Nom et unité de l'indicateur
        "theme": "Mortalité", "higher_is_better": False,  # Thème et indication qu'une valeur faible est préférable
    },  # Fin de la configuration de la mortalité infantile
    "WHOSIS_000003": {  # Code OMS de la mortalité néonatale
        "label": "Mortalité néonatale", "unit": "pour 1 000 naissances vivantes",  # Nom et unité de l'indicateur
        "theme": "Mortalité", "higher_is_better": False,  # Thème et indication qu'une valeur faible est préférable
    },  # Fin de la configuration de la mortalité néonatale
    "WHOSIS_000001": {  # Code OMS de l'espérance de vie à la naissance
        "label": "Espérance de vie à la naissance", "unit": "années",  # Nom et unité de l'indicateur
        "theme": "Contexte", "higher_is_better": True,  # Thème et indication qu'une valeur élevée est préférable
    },  # Fin de la configuration de l'espérance de vie
}  # Fin du dictionnaire des indicateurs OMS

PERCENT_INDICATORS = [k for k, v in INDICATORS.items() if v.get("percent")]  # Construit la liste des indicateurs exprimés en pourcentage
SOURCE_NOTE = (  # Définit les parenthèses du texte de source à afficher
    "Source : OMS, Global Health Observatory "  # Première partie de la mention de source
    "(estimations modélisées et données déclarées)."  # Complète la mention de source
)  # Fin de la constante contenant la note de source
