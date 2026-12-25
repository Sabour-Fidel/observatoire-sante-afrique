
import requests
import pandas as pd

# Adresse du catalogue OMS Afrique
url = "https://data.afro.who.int/api/indicators"

try:
    response = requests.get(url, timeout=30)
    response.raise_for_status()

    data = response.json()

    print("Connexion réussie à l'API OMS")
    print("Type de réponse :", type(data))

    if isinstance(data, dict):
        print("Clés disponibles :", data.keys())

    elif isinstance(data, list):
        print("Nombre d'indicateurs :", len(data))
        df = pd.DataFrame(data)
        print(df.head())

except requests.exceptions.RequestException as e:
    print("Erreur de connexion :", e)

except ValueError:
    print("La réponse reçue n'est pas au format JSON.")
