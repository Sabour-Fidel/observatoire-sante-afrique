# Méthodologie

## Source

Les données proviennent de l'API OData du Global Health Observatory (GHO) de l'OMS :
`https://ghoapi.azureedge.net/api/<CODE_INDICATEUR>`. La liste complète des indicateurs est
disponible sur `https://ghoapi.azureedge.net/api/Indicator`.

## Traitements

1. **Ingestion** : une requête par indicateur, filtrée sur les 21 pays au niveau national.
2. **Sélection des totaux** : lorsque l'indicateur est désagrégé (sexe, milieu de résidence), seule
   la valeur totale est conservée (`SEX_BTSX`, `RESIDENCEAREATYPE_TOTL`).
3. **Nettoyage** : suppression des valeurs manquantes, des doublons et des pays hors périmètre ;
   ajout des noms de pays en français.
4. **Validation** : schéma pandera (types, valeurs positives, couvertures ≤ 100 %, unicité
   indicateur × pays × année). Le pipeline s'arrête si une règle est violée.
5. **Export** : fichier Parquet unique et fichier `metadata.json` (date, nombre de lignes, échecs).

## Limites à garder en tête

- **Estimations modélisées.** Les décès dus au paludisme ou la mortalité maternelle sont estimés
  par modèles lorsque l'état civil est incomplet. Les tendances sont plus fiables que les valeurs
  d'une année isolée.
- **Révisions.** L'OMS révise régulièrement ses séries historiques ; une mise à jour peut modifier
  des valeurs passées.
- **Couverture vaccinale.** Les estimations OMS/UNICEF (WUENIC) peuvent différer des chiffres
  administratifs nationaux.
- **Comparabilité temporelle.** La dernière année disponible n'est pas la même pour tous les pays.
- **Médiane régionale.** Calculée sur les pays suivis uniquement, sans pondération par la population.
