import requests
import pandas as pd
from io import StringIO

BASE_URL = "https://data.afro.who.int/api"

INDICATEURS = [
    "MALARIA_EST_CASES",
    "MALARIA_EST_DEATHS",
    "MALARIA_EST_INCIDENCE",
    "MALARIA_CONF_CASES"
]

try:
    # 1. Télécharger le catalogue
    response = requests.get(f"{BASE_URL}/indicators", timeout=60)
    response.raise_for_status()

    catalogue = pd.DataFrame(response.json())

    print("CONNEXION OMS REUSSIE")
    print("Nombre d'indicateurs :", len(catalogue))

    # 2. Examiner chaque indicateur
    for code in INDICATEURS:

        print("\n" + "=" * 65)
        print("INDICATEUR :", code)

        for niveau, suffixe in [
            ("NATIONAL", ""),
            ("INFRANATIONAL", "_AR")
        ]:

            code_recherche = code + suffixe

            resultat = catalogue[
                catalogue["indicator_code"] == code_recherche
            ]

            print(f"\n--- NIVEAU {niveau} ---")

            if resultat.empty:
                print("Indicateur absent du catalogue.")
                continue

            ligne = resultat.iloc[0]
            dataset = ligne["dataset_table"]

            url = (
                f"{BASE_URL}/data/ic/"
                f"{dataset}/{code_recherche}.csv"
            )

            try:
                r = requests.get(url, timeout=120)
                r.raise_for_status()

                df = pd.read_csv(StringIO(r.text))

                print("Jeu de données :", dataset)
                print("Nombre d'observations :", len(df))
                print("Colonnes :", df.columns.tolist())

                # Identifier les colonnes géographiques
                colonnes_geo = [
                    c for c in df.columns
                    if any(mot in c.upper() for mot in [
                        "ADMIN", "REGION", "DISTRICT",
                        "PROVINCE", "COUNTRY", "ISO3"
                    ])
                ]

                print("Colonnes géographiques :", colonnes_geo)

                for colonne in colonnes_geo:
                    print(
                        f"Valeurs distinctes de {colonne} :",
                        df[colonne].nunique()
                    )

                # Années disponibles
                if "YEAR" in df.columns:
                    annees = sorted(df["YEAR"].dropna().unique())
                    print("Années disponibles :", annees)

                print("\nExemples de données :")
                print(df.head(3).to_string(index=False))

            except requests.exceptions.HTTPError as e:
                print("Erreur HTTP :", e)

            except Exception as e:
                print("Erreur de lecture :", e)

except Exception as e:
    print("Erreur générale :", e)

print("\n===== JEUX DE DONNEES DU PALUDISME =====")

masque = (
    catalogue["indicator_code"]
    .str.contains("MALARIA", case=False, na=False)
)

resultats = catalogue[masque]

print(
    resultats[
        ["indicator_code", "dataset_table", "example_url"]
    ].to_string(index=False)
)

print("\n===== TABLES ADMINISTRATIVES =====")

tables = (
    catalogue["dataset_table"]
    .dropna()
    .unique()
)

for table in sorted(tables):
    if "admin" in table.lower():
        print(table)
