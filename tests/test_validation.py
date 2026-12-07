import pytest

from obs_sante.transform.clean import clean_gho
from obs_sante.validation.schemas import validate

try:
    from pandera.errors import SchemaErrors
except ImportError:  # pragma: no cover
    from pandera.pandas.errors import SchemaErrors


def test_donnees_propres_valides(raw_gho):
    validate(clean_gho(raw_gho))


def test_pourcentage_superieur_a_100_rejete(raw_gho):
    df = clean_gho(raw_gho)
    df.loc[df.indicateur == "WHS4_100", "valeur"] = 130.0
    with pytest.raises(SchemaErrors):
        validate(df)


def test_valeur_negative_rejetee(raw_gho):
    df = clean_gho(raw_gho)
    df.loc[0, "valeur"] = -1.0
    with pytest.raises(SchemaErrors):
        validate(df)
