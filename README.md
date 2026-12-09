# 🩺 Observatoire de santé publique – Afrique subsaharienne francophone

[![CI](https://github.com/Sabour-Fidel/observatoire-sante-afrique/actions/workflows/ci.yml/badge.svg)](https://github.com/Sabour-Fidel/observatoire-sante-afrique/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Licence](https://img.shields.io/badge/licence-MIT-green)

Tableau de bord interactif qui suit des indicateurs clés de santé publique (paludisme, vaccination,
mortalité maternelle et infantile) dans 21 pays d'Afrique subsaharienne francophone, à partir des
données ouvertes de l'Organisation mondiale de la Santé.

🔗 Démo en ligne : https://observatoire-sante-afrique-aajjb3pynopkzkbyzqc4nb.streamlit.app/ 

![Capture d'écran](docs/capture.png) <!-- à ajouter -->

## Pourquoi ce projet

Les données de santé publique sur l'Afrique francophone existent, mais sont dispersées, en anglais
et rarement présentées de façon comparative. Ce projet propose une vue unifiée, en français, mise à
jour automatiquement chaque mois, et documente explicitement les limites des données.

## Ce que le projet démontre

| Compétence | Où la voir |
|---|---|
| Ingestion de données via API (OData) | `src/obs_sante/ingestion/` |
| Nettoyage et harmonisation | `src/obs_sante/transform/` |
| Contrôle qualité des données (pandera) | `src/obs_sante/validation/` |
| Analyse : tendances, médianes régionales, variations | `src/obs_sante/analysis.py` |
| Visualisation interactive (Streamlit, Plotly) | `app/` |
| Tests automatisés (pytest) et lint (ruff) | `tests/`, `.github/workflows/ci.yml` |
| Automatisation du rafraîchissement des données | `.github/workflows/refresh_data.yml` |
| Documentation méthodologique | `docs/` |
| Compréhension du projet | https://github.com/Sabour-Fidel/observatoire-sante-afrique/blob/main/docs/guide_comprehension.md |

## Architecture

```mermaid
flowchart LR
    A[API OMS GHO] --> B[Ingestion]
    B --> C[Nettoyage]
    C --> D[Validation pandera]
    D --> E[(Parquet)]
    E --> F[Tableau de bord Streamlit]
    G[GitHub Actions mensuel] --> B
```

## Indicateurs suivis

Paludisme (incidence, décès estimés), vaccination (DTC3, rougeole 1re dose), mortalité (maternelle,
moins de 5 ans, néonatale) et espérance de vie. Détails dans
[docs/dictionnaire_donnees.md](docs/dictionnaire_donnees.md).

## Installation

```bash
git clone https://github.com/Sabour-Fidel/observatoire-sante-afrique.git
cd observatoire-sante-afrique
python -m venv .venv && source .venv/bin/activate   # Windows : .venv\Scripts\activate
pip install -e ".[dev]"

python -m obs_sante.pipeline      # télécharge et prépare les données
streamlit run app/Accueil.py      # lance le tableau de bord
pytest                            # lance les tests
```

## Constats clés

_À rédiger après exploration des données : 3 à 5 observations chiffrées, par exemple l'évolution
de la mortalité des moins de 5 ans depuis 2000, les pays où la couverture vaccinale a reculé, etc._

## Limites

Une grande partie des chiffres sont des **estimations modélisées** par l'OMS, pas des comptages
directs, et les années disponibles varient selon les pays. Voir [docs/methodologie.md](docs/methodologie.md).

## Feuille de route

- [ ] Ajouter la Banque mondiale (dépenses de santé, PIB par habitant) pour des analyses de corrélation
- [ ] Afficher les intervalles d'incertitude (bornes basse et haute)
- [ ] Ajouter l'accès à l'eau potable et l'assainissement
- [ ] Export PDF d'une fiche pays
- [ ] Version anglaise de l'interface

## Licence

Code sous licence MIT. Les données restent soumises aux conditions de l'OMS : citez la source.
