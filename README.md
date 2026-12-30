# 🩺 Observatoire de santé publique – Afrique subsaharienne francophone

[![CI](https://github.com/VOTRE_PSEUDO/observatoire-sante-afrique/actions/workflows/ci.yml/badge.svg)](https://github.com/VOTRE_PSEUDO/observatoire-sante-afrique/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Licence](https://img.shields.io/badge/licence-MIT-green)

Tableau de bord interactif qui suit **30 indicateurs** de santé publique dans **21 pays**
d'Afrique subsaharienne francophone, à partir des données ouvertes de l'Organisation mondiale de la
Santé : paludisme, vaccination et maladies évitables, mortalité, violence, catastrophes naturelles
et santé mentale.

**🔗 Démo en ligne :** _à ajouter après déploiement_

![Capture d'écran](docs/capture.png) <!-- à ajouter -->

## Pourquoi ce projet

Les données de santé publique sur l'Afrique francophone existent, mais sont dispersées, en anglais
et rarement présentées de façon comparative. Ce projet propose une vue unifiée, en français, mise à
jour automatiquement chaque mois. Les indicateurs sont choisis de façon documentée (exploration du
catalogue de l'OMS et profil de couverture par pays) et les limites des données sont affichées
explicitement.

## Ce que le projet démontre

| Compétence | Où la voir |
|---|---|
| Ingestion de données via API (OData), avec pagination et repli | `src/obs_sante/ingestion/` |
| Exploration et sélection d'indicateurs d'après leur couverture réelle | `src/obs_sante/catalogue.py`, `docs/catalogue_indicateurs_gho.csv` |
| Nettoyage et harmonisation | `src/obs_sante/transform/` |
| Contrôle qualité des données (pandera) | `src/obs_sante/validation/` |
| Analyse : tendances, médianes régionales, variations | `src/obs_sante/analysis.py` |
| Visualisation interactive (Streamlit, Plotly), application multi-pages | `app/` |
| Tests automatisés (pytest) et lint (ruff) | `tests/`, `.github/workflows/ci.yml` |
| Automatisation : mise à jour mensuelle des données, exploration du catalogue | `.github/workflows/` |
| Documentation méthodologique et dictionnaire de données | `docs/` |

## Architecture

```mermaid
flowchart LR
    A[API OMS GHO] --> B[Ingestion]
    B --> C[Nettoyage]
    C --> D[Validation pandera]
    D --> E[(Parquet)]
    E --> F[Tableau de bord Streamlit]
    G[GitHub Actions mensuel] --> B
    H[Catalogue des indicateurs] -. choix des codes .-> B
    A --> H
```

Le pipeline (données) et l'application (affichage) ne communiquent que par le fichier Parquet :
si l'API de l'OMS est indisponible, le tableau de bord continue avec les dernières données.

## Pages du tableau de bord

| Page | Contenu |
|---|---|
| Accueil | Chiffres clés, navigation par thème, repère sur la mortalité infantile, vue d'ensemble filtrable de tous les indicateurs |
| Paludisme | Incidence et décès estimés |
| Vaccination | Couverture vaccinale (13 indicateurs) et cas notifiés de maladies évitables |
| Mortalité | Mortalité maternelle, infantile, néonatale, espérance de vie |
| Violence et catastrophes | Homicides, violence envers les enfants, mortalité due aux catastrophes naturelles |
| Santé mentale | Suicide, dépression, ressources (psychiatres, infirmiers, psychologues) |
| Comparaison | Comparaison de pays sur tous les indicateurs et évolution sur une période |

## Indicateurs suivis

| Thème | Indicateurs |
|---|---|
| Paludisme | Incidence estimée du paludisme; Décès estimés dus au paludisme |
| Vaccination | DTC3 (diphtérie, tétanos, coqueluche), 3e dose; DTC1, 1re dose; Rougeole, 1re dose (MCV1); Rougeole, 2e dose (MCV2); Hépatite B, 3e dose (HepB3); Haemophilus influenzae b, 3e dose (Hib3); Pneumocoque conjugué (PCV, 2e ou 3e dose); Rotavirus, schéma complet; BCG (tuberculose); Fièvre jaune; Méningocoque A conjugué (MenA); HPV (filles de 9 à 14 ans); Nouveaux-nés protégés contre le tétanos néonatal |
| Maladies évitables | Rougeole : cas notifiés; Tétanos néonatal : cas notifiés; Fièvre jaune : cas notifiés |
| Mortalité | Ratio de mortalité maternelle; Mortalité des moins de 5 ans; Mortalité néonatale |
| Contexte | Espérance de vie à la naissance |
| Violence | Taux d'homicides; Enfants de 1 à 17 ans subissant châtiments physiques ou agression psychologique |
| Catastrophes | Mortalité moyenne due aux catastrophes naturelles |
| Santé mentale | Taux de suicide standardisé par âge; Prévalence estimée de la dépression; Psychiatres; Infirmiers en santé mentale; Psychologues en santé mentale |

Liste complète, codes OMS et unités : [docs/dictionnaire_donnees.md](docs/dictionnaire_donnees.md).

## Installation

```bash
git clone https://github.com/VOTRE_PSEUDO/observatoire-sante-afrique.git
cd observatoire-sante-afrique
python -m venv .venv && source .venv/bin/activate   # Windows : .venv\Scripts\activate
pip install -e ".[dev]"

python -m obs_sante.pipeline      # télécharge et prépare les données
streamlit run app/Accueil.py      # lance le tableau de bord
pytest                            # lance les tests
```

Pour explorer d'autres indicateurs de l'OMS avant d'en ajouter :

```bash
python -m obs_sante.catalogue     # écrit docs/catalogue_indicateurs_gho.csv
```

Pour ajouter un indicateur, voir la section « Ajouter un indicateur » du
[dictionnaire de données](docs/dictionnaire_donnees.md).

## Constats clés

_À rédiger après exploration des données : 3 à 5 observations chiffrées, par exemple l'évolution
de la mortalité des moins de 5 ans depuis 2000, les pays où la couverture vaccinale a reculé, etc._

## Limites

- Une grande partie des chiffres sont des **estimations modélisées** par l'OMS, pas des comptages
  directs ; les tendances sont plus fiables que les valeurs d'une année isolée.
- Les années disponibles varient selon les pays.
- Les indicateurs issus d'**enquêtes** (ressources en santé mentale, violence envers les enfants,
  prévalence de la dépression) ont peu d'années et parfois moins de pays.
- Les chiffres sur les maladies évitables sont des **cas notifiés**, sensibles à la qualité de la
  surveillance : un faible nombre de cas peut refléter une sous-notification.

Voir [docs/methodologie.md](docs/methodologie.md).

## Feuille de route

- [x] Exploration du catalogue de l'OMS et sélection documentée des indicateurs
- [x] Thèmes violence, catastrophes naturelles et santé mentale
- [ ] Violence conjugale et violence sexuelle (données réservées aux femmes : adapter le nettoyage)
- [ ] Ajouter la Banque mondiale (dépenses de santé, PIB par habitant) pour des analyses de corrélation
- [ ] Afficher les intervalles d'incertitude (bornes basse et haute)
- [ ] Ajouter l'accès à l'eau potable et l'assainissement
- [ ] Export PDF d'une fiche pays
- [ ] Version anglaise de l'interface

## Licence

Code sous licence MIT. Les données restent soumises aux conditions de l'OMS : citez la source.
