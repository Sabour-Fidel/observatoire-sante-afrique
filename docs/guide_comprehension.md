# Guide de compréhension

*Du besoin métier à l'exploitation · version 1.0 · 09.12.2026*

## 1. Description du projet Observatoire

**Problématique** 

Les données de santé publique produites par l’Organisation mondiale de la Santé (OMS) sont accessibles à travers des ressources hétérogènes, dont la dispersion et les différences de structuration entravent leur exploitation comparative. Ce projet met en œuvre une chaîne reproductible d’ingestion, de l'harmonisation, de contrôle qualité et de restitution analytique, afin de rendre ces données comparables et interprétables pour 21 pays d’Afrique subsaharienne francophone, au moyen d’un tableau de bord interactif.

**Flux de données** 

Données brutes JSON issues de l’API de l’OMS → nettoyage en tableau exploitable → vérification qualité → stockage dans un fichier Parquet → lecture puis visualisation sur cartes et courbes via Streamlit.

**Plan fonctionnel**

- **Le pipeline de données**, exécute selon une périodicité mensuelle, assure l'acquisition, la transformation, la validation et la persistance des données. Il relève du traitement amont et n'intervient pas dans leur représentation visuelle.
- **L'application de restitution**, sollicitée à chaque consultation, exploite les données préalablement préparées et stockées afin de produire les visualisations et les interactions du tableau de bord. Elle n’effectue aucune acquisition auprès de l’API de l’OMS.

Cette séparation constitue un principe structurant de l’architecture : elle découple la disponibilité du service de visualisation de celle de la source externe. En cas d’indisponibilité de l’API de l’OMS, le tableau de bord demeure ainsi opérationnel et restitue le dernier état des données persisté.

## 2. Architecture

```
API OMS (GHO)
   |  JSON via HTTP
   v
ingestion/who_gho.py     télécharge, suit la pagination, garde les pays suivis
   v
transform/clean.py       garde les totaux, renomme, déduplique, fixe les types
   v
validation/schemas.py    contrôle qualité : arrête tout en cas d'anomalie
   v
pipeline.py              orchestre et écrit data/processed/indicateurs.parquet
   v
dashboard.py + app/      lit le Parquet, calcule via analysis.py, affiche
```

Deux automatisations tournent en parallèle sur GitHub : `refresh_data.yml` lance le pipeline chaque mois et enregistre les nouvelles données, `ci.yml` lance les tests et le contrôle de style à chaque modification.

### Les cinq principes de conception

1. **Une responsabilité par module.** Télécharger, nettoyer, valider et afficher sont quatre métiers séparés, donc quatre endroits séparés.
2. **Configuration centralisée.** Pays et indicateurs sont déclarés dans `config.py` uniquement. Ajouter un indicateur revient à modifier un seul fichier.
3. **Échouer tôt et bruyamment.** Mieux vaut un pipeline arrêté qu'un tableau de bord qui affiche silencieusement des chiffres faux (vous l'avez vécu avec l'erreur sur les années 1985).
4. **Fonctions pures.** `clean_gho` et les fonctions de `analysis.py` reçoivent un tableau et en renvoient un autre, sans réseau ni fichier. C'est ce qui les rend faciles à tester.
5. **Reproductibilité.** Tout se reconstruit avec une commande : `python -m obs_sante.pipeline`.

### Pourquoi ces choix techniques

| Choix | Raison |
| --- | --- |
| Parquet plutôt que CSV | Fichier compact, rapide à lire, et il conserve les types (entiers, décimaux) |
| pandera | Décrit les règles de qualité sous forme de schéma lisible, avec un rapport d'erreurs complet |
| Streamlit | Transforme un script Python en application web sans écrire de HTML ni de JavaScript |
| Plotly | Cartes et courbes interactives (survol, zoom) |
| Dossier `src/` + `pip install -e .` | Le package `obs_sante` s'importe de partout, comme une vraie bibliothèque |
| GitHub Actions | Automatise mises à jour et tests sans serveur à gérer |

## 3. Carte du dépôt

```
observatoire-sante-afrique/
├── src/obs_sante/          le cœur du projet (package Python)
│   ├── config.py           pays, indicateurs, chemins
│   ├── ingestion/who_gho.py
│   ├── transform/clean.py
│   ├── validation/schemas.py
│   ├── pipeline.py         chef d'orchestre
│   ├── analysis.py         calculs réutilisables
│   └── dashboard.py        composants d'affichage partagés
├── app/                    pages Streamlit (Accueil + 4 pages)
├── tests/                  tests automatiques pytest
├── data/processed/         données prêtes (Parquet + metadata.json)
├── data/raw/               données brutes (non versionnées)
├── docs/                   méthodologie et dictionnaire de données
├── .github/workflows/      automatisations (CI et mise à jour mensuelle)
└── pyproject.toml          description du projet et dépendances
```

## 4. Lire le code, fichier par fichier

Ordre de lecture conseillé : `config`, `ingestion`, `clean`, `schemas`, `pipeline`, `analysis`, `dashboard`, `app`, `tests`, `workflows`. Ouvrez chaque fichier à côté de ce guide.

### 4.1 `config.py` : la source de vérité

```python
ROOT = Path(__file__).resolve().parents[2]
```

`__file__` est le chemin de ce fichier (`src/obs_sante/config.py`). `.resolve()` le rend absolu, `.parents[2]` remonte de deux niveaux jusqu'à la racine du dépôt. Tous les autres chemins en découlent, donc le projet marche quel que soit l'endroit d'où on le lance.

```python
COUNTRIES = {'BEN': 'Bénin', 'TCD': 'Tchad', ...}
```

Dictionnaire code ISO3 vers nom français. Il sert à trois choses : filtrer les pays, ajouter les noms lisibles, valider les données.

```python
INDICATORS = {'WHS4_100': {'label': ..., 'unit': '%', 'theme': 'Vaccination', 'higher_is_better': True, 'percent': True}, ...}
```

Chaque indicateur a un code OMS, un libellé, une unité, un thème (qui décide de la page où il apparaît), et `higher_is_better` (qui décide de la couleur : vert si plus haut = mieux, rouge sinon). `percent` signale les valeurs qui ne doivent jamais dépasser 100.

```python
PERCENT_INDICATORS = [k for k, v in INDICATORS.items() if v.get('percent')]
```

Compréhension de liste : parcourt le dictionnaire et garde les codes qui portent `percent`. Utilisée par la validation.

### 4.2 `ingestion/who_gho.py` : parler à l'API

```python
COUNTRY_FILTER = '$filter=' + quote("SpatialDimType eq 'COUNTRY'", safe="'")
```

OData est le langage de requête de l'API OMS. Ce filtre demande uniquement les lignes de niveau pays (pas les régions ni le monde). `quote` encode les espaces en `%20`. C'est précisément cet encodage et la simplicité du filtre qui ont réglé l'erreur 400.

`_get_json(url, timeout)` envoie la requête HTTP avec `requests.get`, lève une exception si le serveur répond par une erreur (`raise_for_status`), et renvoie le JSON décodé.

`_fetch_all_pages(url, timeout)` boucle `while url:` : à chaque tour, elle ajoute les lignes du champ `value` et passe au lien `@odata.nextLink` s'il existe. Quand il n'y en a plus, `url` vaut `None` et la boucle s'arrête. C'est le mécanisme standard de pagination.

`fetch_indicator(code, countries)` assemble le tout :

1. Essaie l'URL avec filtre.
2. Si le serveur répond 400, journalise un avertissement et réessaie sans filtre (repli).
3. Construit un `DataFrame` pandas et ne garde que les pays de la liste (`isin`).
4. Ajoute la colonne `IndicatorCode` pour savoir de quel indicateur viennent les lignes.

### 4.3 `transform/clean.py` : du brut au propre

Les données brutes OMS ont des colonnes aux noms techniques (`SpatialDim`, `TimeDim`, `NumericValue`) et plusieurs lignes par pays et année (une par sexe, par milieu de résidence...). `clean_gho` suit ce déroulé :

1. **`df = raw.copy()`** : on travaille sur une copie pour ne jamais modifier l'original.
2. **Colonnes absentes** : si `Dim1`, `Dim2`, `Low` ou `High` n'existent pas pour un indicateur, on les crée vides, ce qui évite les erreurs plus bas.
3. **Garder les totaux** : `Dim1` doit être vide ou valoir un code de `TOTAL_CODES` (deux sexes, tous milieux). On écarte ainsi les lignes « hommes seuls », « femmes seules », etc. `Dim2` doit être vide.
4. **Renommer** : `SpatialDim` devient `iso3`, `TimeDim` devient `annee`, `NumericValue` devient `valeur`, etc.
5. **Filtrer** : pays dans `COUNTRIES` et sans valeur manquante (`dropna`).
6. **Enrichir** : `df['iso3'].map(COUNTRIES)` ajoute le nom français.
7. **Typer** : année en entier, valeurs en décimaux (`pd.to_numeric`).
8. **Dédupliquer** : une seule ligne par indicateur, pays et année.
9. **Ordonner** : sélection des colonnes dans `COLUMNS` et tri.

### 4.4 `validation/schemas.py` : le contrôle qualité

`SCHEMA` est une description de ce qu'un tableau valide doit être :

- `indicateur` : texte, doit exister dans `INDICATORS`.
- `iso3` : texte, doit exister dans `COUNTRIES`.
- `annee` : entier entre 1950 et 2100 (borne élargie après l'incident des années 1985).
- `valeur` : décimal supérieur ou égal à 0.
- `borne_basse` et `borne_haute` : décimaux, vides autorisés (`nullable=True`).
- `unique=[...]` : pas deux lignes pour le même indicateur, pays et année.
- `strict=True` : aucune colonne en trop.
- Règle globale `_pourcentages_valides` : renvoie vrai si la ligne n'est pas à la fois un indicateur en pourcentage et supérieure à 100. Le `~` inverse le résultat (négation booléenne).

`validate` appelle `SCHEMA.validate(df, lazy=True)`. Avec `lazy=True`, pandera collecte **toutes** les anomalies avant de lever l'erreur, au lieu de s'arrêter à la première.

### 4.5 `pipeline.py` : le chef d'orchestre

La fonction `run()` :

1. Boucle sur chaque indicateur et appelle `fetch_indicator` dans un `try`. Si un indicateur échoue (`requests.RequestException`), l'erreur est journalisée et mémorisée, et les autres continuent.
2. Si **aucun** indicateur n'a réussi, elle lève une erreur (c'était votre `RuntimeError` du premier incident).
3. Concatène les résultats et sauvegarde le brut dans `data/raw/gho_raw.csv`.
4. Applique `clean_gho` puis `validate`.
5. Écrit `indicateurs.parquet` et `metadata.json` (date UTC, nombre de lignes, liste des échecs).

Le bloc `if __name__ == '__main__':` en bas permet de lancer le fichier avec `python -m obs_sante.pipeline`. Il ne s'exécute pas quand un autre fichier importe le module.

### 4.6 `analysis.py` : les calculs

- **`latest(df, indicateur)`** : dernière valeur disponible par pays. `groupby('iso3')['annee'].idxmax()` donne, pour chaque pays, la position de la ligne à l'année la plus récente, et `df.loc[...]` récupère ces lignes.
- **`evolution(df, indicateur, debut, fin)`** : variation en pourcentage entre deux années. `pivot_table` met les années en colonnes, on calcule `(fin - debut) / debut * 100`. `np.where` protège contre la division par zéro (résultat vide plutôt qu'erreur).
- **`mediane_regionale(df, indicateur)`** : médiane des pays année par année. La médiane est préférée à la moyenne parce qu'elle résiste aux valeurs extrêmes d'un pays.

### 4.7 `dashboard.py` : composants d'affichage

Principe Streamlit à retenir : **le script entier est ré-exécuté de haut en bas à chaque interaction** (clic sur un curseur, choix d'un pays). Pour éviter de relire le fichier à chaque fois, `@st.cache_data` mémorise le résultat de `load_data()`.

- `require_data()` affiche un avertissement et arrête la page (`st.stop()`) si le fichier Parquet est absent.
- `render_indicator(df, code)` dessine un indicateur complet : curseur d'année (`select_slider`), carte (`px.choropleth` centrée sur l'Afrique, verte ou rouge selon `higher_is_better`), tableau trié du plus en difficulté au mieux, sélecteur de pays par défaut sur les 3 plus touchés, courbe d'évolution avec la médiane régionale en comparaison.
- `render_theme(theme)` appelle `render_indicator` pour tous les indicateurs d'un thème. C'est pourquoi les pages Paludisme, Vaccination et Mortalité ne font que 5 lignes.

L'argument `key=` de chaque widget (par exemple `f'an_{code}'`) donne un identifiant unique, sans quoi deux curseurs identiques sur une même page entreraient en conflit.

### 4.8 `app/` : les pages

Streamlit construit le menu latéral tout seul : `Accueil.py` est la page principale et chaque fichier de `app/pages/` devient une entrée de menu, triée par le préfixe numérique (`1_`, `2_`...). `Accueil.py` affiche quatre indicateurs clés (`st.metric`) et un tableau de synthèse qui indique, pour chaque indicateur, la médiane, le meilleur et le moins bon pays selon `higher_is_better`. `4_Comparaison.py` permet de choisir des pays et une période pour comparer.

### 4.9 `tests/` : le filet de sécurité

| Fichier | Ce qu'il vérifie |
| --- | --- |
| `conftest.py` | Fournit `raw_gho`, de fausses données OMS avec pièges volontaires : doublon, valeur manquante, pays hors zone, ligne « hommes » |
| `test_transform.py` | Le nettoyage garde les totaux, retire les pièges et nomme les pays |
| `test_validation.py` | Des données propres passent, un pourcentage à 130 ou une valeur négative sont rejetés |
| `test_analysis.py` | `latest`, `evolution` et la médiane donnent les bons chiffres |
| `test_ingestion.py` | L'encodage de l'URL, le filtre par pays, le repli après un 400 et la pagination |

Les tests d'ingestion n'appellent **jamais** le vrai réseau : `monkeypatch` remplace `requests.get` par une fausse fonction. Les tests restent ainsi rapides et ne dépendent pas de l'OMS.

### 4.10 `.github/workflows/` : l'automatisation

- **`ci.yml`** se déclenche à chaque push et pull request : installe le projet, lance `ruff check` (style) puis `pytest`. Le badge du README reflète son résultat.
- **`refresh_data.yml`** se déclenche le 1er de chaque mois (`cron: '0 6 1 * *'`) ou à la main (`workflow_dispatch`). Il lance le pipeline puis enregistre dans le dépôt uniquement si les données ont changé (`git diff --staged --quiet ||`). `permissions: contents: write` lui donne le droit d'écrire.

### 4.11 `pyproject.toml` et `requirements.txt`

`pyproject.toml` décrit le projet : nom, version, dépendances, outils de développement (`[dev]`) et réglages de ruff et pytest. `pip install -e .` installe le projet en mode « éditable » : vos modifications sont immédiatement prises en compte. `requirements.txt` contient `-e .` pour que Streamlit Cloud installe le même ensemble.

## 5. Suivre une donnée de bout en bout

Prenons la mortalité des moins de 5 ans au Tchad en 2020.

1. **Source** : l'API renvoie une ligne JSON avec `SpatialDim: 'TCD'`, `TimeDim: 2020`, `Dim1: 'SEX_BTSX'`, `NumericValue: 110.0`. Il y a aussi des lignes pour chaque sexe.
2. **Ingestion** : la ligne entre dans un `DataFrame`, `IndicatorCode` vaut `MDG_0000000007`.
3. **Nettoyage** : la ligne `SEX_BTSX` est conservée (`Dim1` est dans `TOTAL_CODES`), les lignes « hommes » et « femmes » sont écartées. Les colonnes sont renommées et le nom `Tchad` est ajouté.
4. **Validation** : année dans l'intervalle, valeur positive, combinaison unique : la ligne passe.
5. **Stockage** : elle rejoint `indicateurs.parquet`.
6. **Affichage** : la page Mortalité charge le fichier, `select_slider` sélectionne 2020, `px.choropleth` colore le Tchad en rouge, `latest` le classe parmi les pays les plus touchés.

## 6. Les deux incidents et leurs leçons

**Erreur 400 de l'API.** Les 8 indicateurs échouaient avec la même erreur, ce qui prouvait que le problème venait de la requête et non des codes. La cause probable : un filtre trop complexe (21 conditions « ou ») et un encodage des espaces en `+`. Solution : filtre simple, filtrage des pays côté Python, repli automatique, pagination. *Leçon : face à une erreur identique partout, cherchez ce que toutes les requêtes ont en commun.*

**Validation des années.** La règle imposait 1990 minimum, les données OMS commencent en 1985 pour certains indicateurs. *Leçon : une règle de validation est une hypothèse. Quand elle échoue, vérifiez d'abord si c'est la donnée ou la règle qui est fausse.*

## 7. Glossaire

| Terme | Définition |
| --- | --- |
| API | Interface permettant à un programme de demander des données à un serveur |
| OData | Convention de requête sur des données web (filtres, pagination) |
| JSON | Format texte d'échange de données structurées |
| DataFrame | Tableau de données en mémoire, objet central de pandas |
| Parquet | Format de fichier colonnaire, compact et typé |
| ISO3 | Code pays à trois lettres (TCD, SEN...) |
| Pipeline | Suite d'étapes automatisées qui transforme des données |
| Schéma | Description formelle de la structure et des règles d'un tableau |
| CI | Intégration continue : tests lancés automatiquement à chaque modification |
| Cron | Planification d'une tâche à intervalles réguliers |
| Choroplèthe | Carte dont les zones sont colorées selon une valeur |
| Médiane | Valeur centrale d'une série, insensible aux valeurs extrêmes |
| Mock / monkeypatch | Remplacer une fonction réelle par une fausse pendant un test |
| Mode éditable | Installation qui reflète immédiatement vos modifications de code |

## 8. Feuille de route d'apprentissage

Chaque étape se termine par un exercice concret. Comptez environ une soirée par étape.

1. **Lire sans modifier.** Suivez le parcours du chapitre 4 avec le code ouvert. Exercice : dessinez de mémoire le schéma d'architecture, puis comparez avec le chapitre 2.
2. **Exécuter en local.** Installez le projet (`pip install -e '.[dev]'`), lancez `python -m obs_sante.pipeline` puis `streamlit run app/Accueil.py`. Exercice : ouvrez `metadata.json` et expliquez chaque champ.
3. **Jouer avec les tests.** Lancez `pytest -v`. Exercice : cassez volontairement une règle (par exemple, supprimez `drop_duplicates` dans `clean.py`) et regardez quel test échoue, puis annulez.
4. **Ajouter un indicateur.** Cherchez un code sur l'API des indicateurs OMS, ajoutez-le dans `INDICATORS` avec un thème existant, relancez le pipeline. Exercice : vérifiez qu'il apparaît sans toucher à aucun autre fichier.
5. **Ajouter une fonction d'analyse.** Exemple : `classement(df, indicateur, annee)`. Écrivez d'abord le test, puis la fonction, puis affichez le résultat dans une page.
6. **Explorer en notebook.** Dans `notebooks/`, importez `from obs_sante import analysis`, chargez le Parquet et rédigez vos 3 à 5 constats chiffrés pour le README.
7. **Ajouter une source.** Créez `ingestion/world_bank.py` (dépenses de santé, PIB par habitant), faites-la passer par le même nettoyage et la même validation, puis explorez les corrélations.
8. **Afficher l'incertitude.** Utilisez `borne_basse` et `borne_haute` pour ajouter une bande d'incertitude sur les courbes.
9. **Préparer la présentation.** Rédigez le récit du projet en 3 minutes : problème, données, architecture, une difficulté résolue, un constat.

## 9. Questions d'entretien probables

**Pourquoi séparer le pipeline de l'application ?** Pour que l'affichage soit rapide et indépendant de la disponibilité de l'API, et pour pouvoir tester chaque partie isolément.

**Comment garantissez-vous la qualité des données ?** Un schéma pandera bloque le pipeline si une règle est violée (plages, unicité, pourcentages), et les fonctions de nettoyage sont couvertes par des tests.

**Quelle difficulté avez-vous rencontrée ?** Les deux incidents du chapitre 6 : une erreur 400 diagnostiquée en comparant les requêtes entre elles, et une règle de validation trop stricte corrigée après vérification des données.

**Quelles sont les limites des données ?** Beaucoup de valeurs sont des estimations modélisées, les séries sont révisées par l'OMS, et la dernière année disponible varie selon les pays (voir `docs/methodologie.md`).

**Comment feriez-vous évoluer le projet ?** Ajouter d'autres sources (Banque mondiale), des intervalles d'incertitude, des fiches pays en PDF, et passer le stockage sur DuckDB si les volumes augmentent.
