# Dictionnaire de données

## Fichier `data/processed/indicateurs.parquet`

| Colonne | Type | Description |
|---|---|---|
| `indicateur` | texte | Code de l'indicateur OMS |
| `iso3` | texte | Code pays ISO 3166-1 alpha-3 |
| `pays` | texte | Nom du pays en français |
| `annee` | entier | Année de référence |
| `valeur` | décimal | Valeur de l'indicateur (total national) |
| `borne_basse` | décimal | Borne basse de l'intervalle d'incertitude, si fournie |
| `borne_haute` | décimal | Borne haute de l'intervalle d'incertitude, si fournie |

## Indicateurs

| Code OMS | Libellé | Unité |
|---|---|---|
| `MALARIA_EST_INCIDENCE` | Incidence estimée du paludisme | pour 1 000 personnes à risque |
| `MALARIA_EST_DEATHS` | Décès estimés dus au paludisme | décès |
| `WHS4_100` | Couverture vaccinale DTC3 (1 an) | % |
| `WHS8_110` | Couverture vaccinale rougeole, 1re dose (1 an) | % |
| `MDG_0000000026` | Ratio de mortalité maternelle | pour 100 000 naissances vivantes |
| `MDG_0000000007` | Mortalité des moins de 5 ans | pour 1 000 naissances vivantes |
| `WHOSIS_000003` | Mortalité néonatale | pour 1 000 naissances vivantes |
| `WHOSIS_000001` | Espérance de vie à la naissance | années |

Pour ajouter un indicateur : ajoutez son code dans `INDICATORS` (`src/obs_sante/config.py`) avec
un thème existant ou nouveau, puis relancez le pipeline.
