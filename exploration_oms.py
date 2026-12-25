```python
import requests
import pandas as pd

url = "https://data.afro.who.int/api/indicators"

try:
    response = requests.get(url, timeout=30)
    response.raise_for_status()

    data = response.json()
    df = pd.DataFrame(data)

    print("CONNEXION OMS REUSSIE")
    print("Nombre total d'indicateurs :", len(df))

    print("\nCOLONNES DISPONIBLES :")
    print(df.columns.tolist())

    themes = {
        "PALUDISME": ["MALARIA", "PALUDISME"],
        "VACCINATION": ["VACCIN", "IMMUNIZATION", "IMMUNISATION"],
        "MORTALITE": ["MORTALITY", "MORTALITE", "MATERNAL", "NEONATAL"],
        "NUTRITION": ["NUTRITION", "STUNTING", "WASTING"]
    }

    for theme, mots_cles in themes.items():

        print(f"\n========== {theme} ==========")

        colonnes_texte = df.select_dtypes(include="object")

        masque = colonnes_texte.apply(
            lambda colonne: colonne.str.contains(
                "|".join(mots_cles),
                case=False,
                na=False
            )
        ).any(axis=1)

        resultat = df[masque]

        print("Nombre de résultats :", len(resultat))
        print(resultat.head(15).to_string(index=False))

except Exception as e:
    print("Erreur :", e)
```
