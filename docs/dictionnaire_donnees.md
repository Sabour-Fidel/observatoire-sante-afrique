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

Les codes ont été vérifiés avec le catalogue `docs/catalogue_indicateurs_gho.csv`, produit par
`python -m obs_sante.catalogue`.


### Paludisme

| Code OMS | Libellé | Unité | Meilleur si |
|---|---|---|---|
| `MALARIA_EST_INCIDENCE` | Incidence estimée du paludisme | pour 1 000 pers. à risque | plus bas |
| `MALARIA_EST_DEATHS` | Décès estimés dus au paludisme | décès | plus bas |

### Vaccination

| Code OMS | Libellé | Unité | Meilleur si |
|---|---|---|---|
| `WHS4_100` | DTC3 (diphtérie, tétanos, coqueluche), 3e dose | % | plus haut |
| `VACCINECOVERAGE_DTP1` | DTC1, 1re dose | % | plus haut |
| `WHS8_110` | Rougeole, 1re dose (MCV1) | % | plus haut |
| `MCV2` | Rougeole, 2e dose (MCV2) | % | plus haut |
| `WHS4_117` | Hépatite B, 3e dose (HepB3) | % | plus haut |
| `WHS4_129` | Haemophilus influenzae b, 3e dose (Hib3) | % | plus haut |
| `PCV3` | Pneumocoque conjugué (PCV, 2e ou 3e dose) | % | plus haut |
| `ROTAC` | Rotavirus, schéma complet | % | plus haut |
| `WHS4_543` | BCG (tuberculose) | % | plus haut |
| `VACCINECOVERAGE_YFV` | Fièvre jaune | % | plus haut |
| `VACCINECOVERAGE_MENA_C` | Méningocoque A conjugué (MenA) | % | plus haut |
| `SDGHPVRECEIVED` | HPV (filles de 9 à 14 ans) | % | plus haut |
| `WHS4_128` | Nouveaux-nés protégés contre le tétanos néonatal | % | plus haut |

### Maladies évitables

| Code OMS | Libellé | Unité | Meilleur si |
|---|---|---|---|
| `WHS3_62` | Rougeole : cas notifiés | cas | plus bas |
| `WHS3_56` | Tétanos néonatal : cas notifiés | cas | plus bas |
| `WHS3_50` | Fièvre jaune : cas notifiés | cas | plus bas |

### Mortalité

| Code OMS | Libellé | Unité | Meilleur si |
|---|---|---|---|
| `MDG_0000000026` | Ratio de mortalité maternelle | pour 100 000 naissances vivantes | plus bas |
| `MDG_0000000007` | Mortalité des moins de 5 ans | pour 1 000 naissances vivantes | plus bas |
| `WHOSIS_000003` | Mortalité néonatale | pour 1 000 naissances vivantes | plus bas |

### Contexte

| Code OMS | Libellé | Unité | Meilleur si |
|---|---|---|---|
| `WHOSIS_000001` | Espérance de vie à la naissance | années | plus haut |

### Violence

| Code OMS | Libellé | Unité | Meilleur si |
|---|---|---|---|
| `VIOLENCE_HOMICIDERATE` | Taux d'homicides | pour 100 000 hab. | plus bas |
| `CHILDVIOL` | Enfants de 1 à 17 ans subissant châtiments physiques ou agression psychologique | % (dernier mois) | plus bas |

### Catastrophes

| Code OMS | Libellé | Unité | Meilleur si |
|---|---|---|---|
| `SDGDISASTER` | Mortalité moyenne due aux catastrophes naturelles | pour 100 000 hab. | plus bas |

### Santé mentale

| Code OMS | Libellé | Unité | Meilleur si |
|---|---|---|---|
| `MH_12` | Taux de suicide standardisé par âge | pour 100 000 hab. | plus bas |
| `GDO_q35` | Prévalence estimée de la dépression | % | plus bas |
| `MH_6` | Psychiatres | pour 100 000 hab. | plus haut |
| `MH_7` | Infirmiers en santé mentale | pour 100 000 hab. | plus haut |
| `MH_9` | Psychologues en santé mentale | pour 100 000 hab. | plus haut |

## Ajouter un indicateur

1. Lancez `python -m obs_sante.catalogue` (ou le workflow « Explorer le catalogue d'indicateurs »)
   et repérez le code dans `docs/catalogue_indicateurs_gho.csv`. La colonne
   `utilisable_en_l_etat` indique si le nettoyage actuel le gère.
2. Ajoutez-le dans `INDICATORS` (`src/obs_sante/config.py`) avec un thème existant ou nouveau ;
   ajoutez `percent: True` s'il s'agit d'un pourcentage.
3. Relancez le pipeline.
