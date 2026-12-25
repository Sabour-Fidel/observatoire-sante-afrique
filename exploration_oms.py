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

# Listes pour conserver les résultats de l'audit
resultats = []
details_tous_pays = []

# ==================================================
# 2. RECUPERATION DU CATALOGUE OMS AFRO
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

        print(f"Nombre total de lignes dans la source : {len(df)}")
        print("Colonnes :", list(df.columns))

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

        # --------------------------------------------------
        # 3.1 Filtrer les 21 pays de Lamana
        # --------------------------------------------------

        df["ADMIN_0_ISO3_CODE"] = (
            df["ADMIN_0_ISO3_CODE"].astype(str).str.strip()
        )

        df = df[
            df["ADMIN_0_ISO3_CODE"].isin(PAYS.keys())
        ].copy()

        df["YEAR"] = pd.to_numeric(df["YEAR"], errors="coerce")
        df[code] = pd.to_numeric(df[code], errors="coerce")

        df = df.dropna(subset=["YEAR"])
        df["YEAR"] = df["YEAR"].astype(int)

        # --------------------------------------------------
        # 3.2 Disponibilité réelle par pays
        # --------------------------------------------------

        donnees_valides = df.dropna(subset=[code]).copy()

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

        # Ajouter aussi les pays sans aucune valeur
        detail_pays = (
            pd.DataFrame({"ADMIN_0_ISO3_CODE": list(PAYS.keys())})
            .merge(detail_pays, on="ADMIN_0_ISO3_CODE", how="left")
        )

        detail_pays["Pays"] = detail_pays[
            "ADMIN_0_ISO3_CODE"
        ].map(PAYS)

        detail_pays["Indicateur"] = code

        detail_pays = detail_pays[
            [
                "Indicateur",
                "ADMIN_0_ISO3_CODE",
                "Pays",
                "premiere_annee",
                "derniere_annee",
                "annees_disponibles"
            ]
        ]

        details_tous_pays.append(detail_pays)

        print("\nDisponibilité réelle par pays :")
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

        # --------------------------------------------------
        # 3.3 Couverture et complétude globale
        # --------------------------------------------------

        pays_couverts = donnees_valides[
            "ADMIN_0_ISO3_CODE"
        ].unique().tolist()

        pays_absents = sorted(set(PAYS.keys()) - set(pays_couverts))

        if not donnees_valides.empty:
            annee_debut = int(donnees_valides["YEAR"].min())
            annee_fin = int(donnees_valides["YEAR"].max())

            nombre_annees = annee_fin - annee_debut + 1
            total_attendu = len(PAYS) * nombre_annees

            valeurs_valides = (
                donnees_valides[
                    ["ADMIN_0_ISO3_CODE", "YEAR"]
                ]
                .drop_duplicates()
            )

            total_renseigne = len(valeurs_valides)
            total_manquant = total_attendu - total_renseigne

            taux_completude = (
                total_renseigne / total_attendu * 100
                if total_attendu else 0
            )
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
            "Première année renseignée": annee_debut,
            "Dernière année renseignée": annee_fin,
            "Nombre d'années dans la période": nombre_annees,
            "Couples pays-années renseignés": total_renseigne,
            "Couples pays-années attendus": total_attendu,
            "Couples pays-années manquants": total_manquant,
            "Complétude (%)": round(taux_completude, 2),
            "Statut": "OK"
        }

        resultats.append(resultat)

        print("\nBilan de l'indicateur :")
        print(f"Pays couverts : {len(pays_couverts)}/21")
        print(f"Période avec données : {annee_debut} - {annee_fin}")
        print(f"Complétude : {taux_completude:.2f}%")

    except requests.exceptions.RequestException as e:
        print(f"Erreur de connexion ou de téléchargement pour {code} : {e}")
        resultats.append({
            "Indicateur": code,
            "Jeu de données": dataset,
            "Statut": f"Erreur HTTP : {e}"
        })

    except Exception as e:
        print(f"Erreur de traitement pour {code} : {e}")
        resultats.append({
            "Indicateur": code,
            "Jeu de données": dataset,
            "Statut": f"Erreur de traitement : {e}"
        })

# ==================================================
# 4. EXPORT DU TABLEAU RECAPITULATIF
# ==================================================

audit = pd.DataFrame(resultats)

print("\n" + "=" * 80)
print("TABLEAU RECAPITULATIF DE L'AUDIT")
print("=" * 80)
print(audit.to_string(index=False))

audit.to_csv(
    "audit_paludisme.csv",
    index=False,
    encoding="utf-8-sig"
)

# ==================================================
# 5. EXPORT DE LA DISPONIBILITE PAR PAYS
# ==================================================

if details_tous_pays:
    audit_detail = pd.concat(details_tous_pays, ignore_index=True)

    print("\n" + "=" * 80)
    print("DISPONIBILITE DETAILLEE PAR PAYS")
    print("=" * 80)
    print(audit_detail.to_string(index=False))

    audit_detail.to_csv(
        "audit_paludisme_detail_pays.csv",
        index=False,
        encoding="utf-8-sig"
    )

print("\nFichiers créés :")
print("- audit_paludisme.csv")
print("- audit_paludisme_detail_pays.csv")
