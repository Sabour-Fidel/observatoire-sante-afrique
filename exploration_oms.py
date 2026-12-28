import requests
import pandas as pd
from io import StringIO

BASE_URL = "https://data.afro.who.int/api"
PAYS = {
    "BEN": "Bénin", "BFA": "Burkina Faso", "BDI": "Burundi",
    "CMR": "Cameroun", "CAF": "Centrafrique", "TCD": "Tchad",
    "COM": "Comores", "COG": "Congo", "COD": "RD Congo",
    "CIV": "Côte d'Ivoire", "DJI": "Djibouti", "GAB": "Gabon",
    "GNQ": "Guinée équatoriale", "GIN": "Guinée", "MDG": "Madagascar",
    "MLI": "Mali", "MRT": "Mauritanie", "NER": "Niger",
    "RWA": "Rwanda", "SEN": "Sénégal", "TGO": "Togo"
}
INDICATEURS = [
    "MALARIA_EST_CASES", "MALARIA_EST_DEATHS", "MALARIA_EST_INCIDENCE",
    "MALARIA_ITN_COVERAGE", "MALARIA_IPTP3_COVERAGE",
    "MALARIA_CONF_CASES", "MALARIA_SUSPECTS"
]

def main():
    print("Connexion au catalogue OMS AFRO...")
    r = requests.get(f"{BASE_URL}/indicators", timeout=60)
    r.raise_for_status()
    catalogue = pd.DataFrame(r.json())
    print(f"Catalogue chargé : {len(catalogue)} indicateurs")

    resumes, details, annees_absentes = [], [], []
    doublons_tous, anomalies_toutes, erreurs = [], [], []

    for code in INDICATEURS:
        print(f"\n--- {code} ---")
        try:
            match = catalogue[catalogue["indicator_code"] == code]
            if match.empty:
                raise ValueError("Indicateur absent du catalogue")
            dataset = match.iloc[0]["dataset_table"]
            url = f"{BASE_URL}/data/ic/{dataset}/{code}.csv"
            resp = requests.get(url, timeout=120)
            resp.raise_for_status()
            df = pd.read_csv(StringIO(resp.text))

            required = ["ADMIN_0_ISO3_CODE", "YEAR", code]
            missing_cols = [c for c in required if c not in df.columns]
            if missing_cols:
                raise ValueError("Colonnes absentes : " + ", ".join(missing_cols))

            df = df[required].copy()
            df["ADMIN_0_ISO3_CODE"] = df["ADMIN_0_ISO3_CODE"].astype(str).str.strip()
            df["YEAR"] = pd.to_numeric(df["YEAR"], errors="coerce")
            df[code] = pd.to_numeric(df[code], errors="coerce")
            df = df[df["ADMIN_0_ISO3_CODE"].isin(PAYS)].copy()

            invalid_year = df[df["YEAR"].isna()].copy()
            df = df.dropna(subset=["YEAR"]).copy()
            df["YEAR"] = df["YEAR"].astype(int)

            counts = df.groupby(["ADMIN_0_ISO3_CODE", "YEAR"]).size()
            dup_keys = counts[counts > 1].reset_index(name="nombre_lignes")
            dup_rows = df.merge(
                dup_keys, on=["ADMIN_0_ISO3_CODE", "YEAR"], how="inner"
            )
            if not dup_rows.empty:
                dup_rows.insert(0, "Indicateur", code)
                dup_rows.insert(1, "Jeu de données", dataset)
                doublons_tous.append(dup_rows)

            miss_year_rows, anomaly_rows = [], []
            for iso3, country in PAYS.items():
                part = df[df["ADMIN_0_ISO3_CODE"] == iso3].copy()
                valid = part.dropna(subset=[code])
                years = sorted(valid["YEAR"].unique().tolist())

                if years:
                    first, last = int(years[0]), int(years[-1])
                    missing_years = sorted(set(range(first, last + 1)) - set(years))
                else:
                    first = last = None
                    missing_years = []

                country_dup = dup_keys[dup_keys["ADMIN_0_ISO3_CODE"] == iso3]
                duplicate_keys = len(country_dup)
                extra_duplicate_rows = int(
                    (country_dup["nombre_lignes"] - 1).sum()
                ) if duplicate_keys else 0
                null_count = int(part[code].isna().sum())
                negative = part[part[code] < 0].copy()

                details.append({
                    "Indicateur": code, "Jeu de données": dataset,
                    "Code pays": iso3, "Pays": country,
                    "Lignes source": len(part), "Lignes sans valeur": null_count,
                    "Première année renseignée": first,
                    "Dernière année renseignée": last,
                    "Années distinctes renseignées": len(years),
                    "Nombre années manquantes": len(missing_years),
                    "Années manquantes": ", ".join(map(str, missing_years)),
                    "Clés pays-année dupliquées": duplicate_keys,
                    "Lignes excédentaires doublons": extra_duplicate_rows,
                    "Valeurs négatives": len(negative),
                    "Continuité": (
                        "Continue" if years and not missing_years
                        else "Discontinue" if years
                        else "Aucune donnée renseignée"
                    )
                })

                for year in missing_years:
                    miss_year_rows.append({
                        "Indicateur": code, "Jeu de données": dataset,
                        "Code pays": iso3, "Pays": country,
                        "Année manquante": year
                    })

                if null_count:
                    nulls = part[part[code].isna()].copy()
                    nulls.insert(0, "Indicateur", code)
                    nulls.insert(1, "Pays", country)
                    anomaly_rows.append(nulls)
                if len(negative):
                    negative.insert(0, "Indicateur", code)
                    negative.insert(1, "Pays", country)
                    anomaly_rows.append(negative)

            if miss_year_rows:
                annees_absentes.extend(miss_year_rows)
            if anomaly_rows:
                anomalies_toutes.extend(anomaly_rows)

            detail_code = pd.DataFrame([x for x in details if x["Indicateur"] == code])
            resumes.append({
                "Indicateur": code, "Jeu de données": dataset,
                "Pays avec données": int((detail_code["Années distinctes renseignées"] > 0).sum()),
                "Pays sans donnée": int((detail_code["Années distinctes renseignées"] == 0).sum()),
                "Pays continus": int((detail_code["Continuité"] == "Continue").sum()),
                "Pays avec lacunes": int((detail_code["Nombre années manquantes"] > 0).sum()),
                "Années manquantes total": sum(len(x["Année manquante"] and [x] or []) for x in miss_year_rows),
                "Clés pays-année dupliquées": len(dup_keys),
                "Lignes excédentaires doublons": int((dup_keys["nombre_lignes"] - 1).sum()) if len(dup_keys) else 0,
                "Lignes sans valeur": int(df[code].isna().sum()),
                "Valeurs négatives": int((df[code] < 0).sum()),
                "Lignes avec année invalide": len(invalid_year)
            })
            print(
                f"Pays continus : {resumes[-1]['Pays continus']}/21 | "
                f"années manquantes : {resumes[-1]['Années manquantes total']} | "
                f"doublons : {len(dup_keys)} | valeurs nulles : {resumes[-1]['Lignes sans valeur']}"
            )
            if len(invalid_year):
                invalid_year.insert(0, "Indicateur", code)
                invalid_year.insert(1, "Anomalie", "Année invalide")
                anomalies_toutes.append(invalid_year)

        except Exception as exc:
            print(f"ERREUR : {exc}")
            erreurs.append({"Indicateur": code, "Erreur": str(exc)})

    def combine(items, columns=None):
        return pd.concat(items, ignore_index=True) if items else pd.DataFrame(columns=columns)

    resume_df = pd.DataFrame(resumes)
    detail_df = pd.DataFrame(details)
    missing_df = pd.DataFrame(annees_absentes)
    duplicate_df = combine(doublons_tous)
    anomaly_df = combine(anomalies_toutes)
    error_df = pd.DataFrame(erreurs)

    outputs = {
        "audit_continuite_resume.csv": resume_df,
        "audit_continuite_pays.csv": detail_df,
        "audit_annees_manquantes.csv": missing_df,
        "audit_doublons_pays_annee.csv": duplicate_df,
        "audit_anomalies_valeurs.csv": anomaly_df,
        "audit_erreurs.csv": error_df
    }
    for filename, table in outputs.items():
        table.to_csv(filename, index=False, encoding="utf-8-sig")

    print("\n=== SYNTHESE ===")
    if not resume_df.empty:
        print(resume_df.to_string(index=False))
    print("\nFichiers générés :")
    for filename in outputs:
        print("-", filename)
    if erreurs:
        print("\nCertains indicateurs n'ont pas pu être audités :")
        print(error_df.to_string(index=False))

if __name__ == "__main__":
    main()
