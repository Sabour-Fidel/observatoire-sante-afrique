import requests
import pandas as pd
from io import StringIO

# ==================================================
# 1. CONFIGURATION
# ==================================================

BASE_URL = "https://data.afro.who.int/api"

PAYS = {
    "BEN": "Bénin",
    "BFA": "Burkina Faso",
    "BDI": "Burundi",
    "CMR": "Cameroun",
    "CAF": "Centrafrique",
    "TCD": "Tchad",
    "COM": "Comores",
    "COG": "Congo",
    "COD": "RD Congo",
    "CIV": "Côte d'Ivoire",
    "DJI": "Djibouti",
    "GAB": "Gabon",
    "GNQ": "Guinée équatoriale",
    "GIN": "Guinée",
    "MDG": "Madagascar",
    "MLI": "Mali",
    "MRT": "Mauritanie",
    "NER": "Niger",
    "RWA": "Rwanda",
    "SEN": "Sénégal",
    "TGO": "Togo"
}

INDICATEURS = [
    "MALARIA_EST_CASES",
    "MALARIA_EST_DEATHS",
    "MALARIA_EST_INCIDENCE",
    "MALARIA_ITN_COVERAGE",
    "MALARIA_IPTP3_COVERAGE",
    "MALARIA_CONF_CASES",
    "MALARIA_SUSPECTS"
]

# ==================================================
# 2. RECUPERATION DU CATALOGUE
# ==================================================

print("Connexion au catalogue OMS AFRO...")

url_catalogue = f"{BASE_URL}/indicators"
response = requests.get(url_catalogue, timeout=60)
response.raise_for_status()

catalogue = pd.DataFrame(response.json())

print(f"Catalogue chargé : {len(catalogue)} indicateurs")

# ==================================================
# 3. AUDIT DES SEPT INDICATEURS
# ==================================================

resultats = []

for code in INDICATEURS:

    print("\n" + "=" * 60)
    print(f"INDICATEUR : {code}")

    correspondance = catalogue[
        catalogue["indicator_code"] == code
    ]

    if correspondance.empty:
        print("Indicateur absent du catalogue.")
        resultats.append({
            "Indicateur": code,
            "Statut": "Absent du catalogue"
        })
        continue

    dataset = correspondance.iloc[0]["dataset_table"]

    url = f"{BASE_URL}/data/ic/{dataset}/{code}.csv"

    try:
        r = requests.get(url, timeout=120)
        r.raise_for_status()

        df = pd.read_csv(StringIO(r.text))

        print(f"Nombre total de lignes : {len(df)}")
        print("Colonnes :", list(df.columns))

        # Vérifier les colonnes indispensables
        colonnes_requises = [
            "ADMIN_0_ISO3_CODE",
            "YEAR",
            code
        ]

        if not all(col in df.columns for col in colonnes_requises):
            print("Structure inattendue : colonnes nécessaires absentes.")
            resultats.append({
                "Indicateur": code,
                "Jeu de données": dataset,
                "Statut": "Structure inattendue"
            })
            continue

        # Conserver uniquement nos 21 pays
        df["ADMIN_0_ISO3_CODE"] = (
            df["ADMIN_0_ISO3_CODE"].astype(str).str.strip()
        )

        df = df[
            df["ADMIN_0_ISO3_CODE"].isin(PAYS.keys())
        ].copy()

        # Convertir les années et les valeurs
        df["YEAR"] = pd.to_numeric(df["YEAR"], errors="coerce")
        df[code] = pd.to_numeric(df[code], errors="coerce")

        df = df.dropna(subset=["YEAR"])
        df["YEAR"] = df["YEAR"].astype(int)

        # ==========================================
# DISPONIBILITE REELLE PAR PAYS
# ==========================================

donnees_valides = df.dropna(subset=[code]).copy()

pays_couverts = donnees_valides[
    "ADMIN_0_ISO3_CODE"
].unique().tolist()

# Tableau détaillé par pays
detail_pays = (
    donnees_valides
    .groupby("ADMIN_0_ISO3_CODE")
    .agg(
        premiere_annee=("YEAR", "min"),
        derniere_annee=("YEAR", "max"),
        annees_disponibles=("YEAR", "nunique")
    )
    .reset_index()
)

detail_pays["Pays"] = detail_pays[
    "ADMIN_0_ISO3_CODE"
].map(PAYS)

detail_pays["Indicateur"] = code

print("\nDisponibilité par pays :")
print(
    detail_pays[
        [
            "Pays",
            "premiere_annee",
            "derniere_annee",
            "annees_disponibles"
        ]
    ].to_string(index=False)
)

        pays_absents = sorted(set(PAYS.keys()) - set(pays_couverts))

        # Période disponible
        if not df.empty:
            annee_debut = int(df["YEAR"].min())
            annee_fin = int(df["YEAR"].max())

            nombre_annees = annee_fin - annee_debut + 1

            # Nombre de couples pays-année attendus
            total_attendu = len(PAYS) * nombre_annees

            # Nombre de couples pays-année avec valeur
            valeurs_valides = (
                df.dropna(subset=[code])
                [["ADMIN_0_ISO3_CODE", "YEAR"]]
                .drop_duplicates()
            )

            total_renseigne = len(valeurs_valides)

            taux_completude = (
                total_renseigne / total_attendu * 100
                if total_attendu else 0
            )

            total_manquant = total_attendu - total_renseigne

        else:
            annee_debut = None
            annee_fin = None
            nombre_annees = 0
            total_attendu = 0
            total_renseigne = 0
            total_manquant = 0
            taux_completude = 0

        resultat = {
            "Indicateur": code,
            "Jeu de données": dataset,
            "Pays couverts": len(pays_couverts),
            "Pays sur 21": len(PAYS),
            "Pays absents": ", ".join(pays_absents),
            "Première année": annee_debut,
            "Dernière année": annee_fin,
            "Nombre d'années": nombre_annees,
            "Couples pays-années renseignés": total_renseigne,
            "Couples pays-années attendus": total_attendu,
            "Couples pays-années manquants": total_manquant,
            "Complétude (%)": round(taux_completude, 2),
            "Statut": "OK"
        }

        resultats.append(resultat)

        print(f"Pays couverts : {len(pays_couverts)}/21")
        print(f"Période : {annee_debut} - {annee_fin}")
        print(f"Complétude : {taux_completude:.2f}%")

        print("Pays couverts :")
        print(", ".join(
            PAYS[p] for p in pays_couverts
        ))

    except Exception as e:
        print(f"Erreur pour {code} : {e}")

        resultats.append({
            "Indicateur": code,
            "Jeu de données": dataset,
            "Statut": f"Erreur : {e}"
        })

# ==================================================
# 4. TABLEAU RECAPITULATIF
# ==================================================

audit = pd.DataFrame(resultats)

print("\n")
print("=" * 80)
print("TABLEAU FINAL D'AUDIT DES INDICATEURS")
print("=" * 80)

print(audit.to_string(index=False))

# Export CSV
audit.to_csv(
    "audit_paludisme.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nFichier créé : audit_paludisme.csv")
