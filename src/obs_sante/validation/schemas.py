"""Contrôle qualité des données nettoyées avec pandera."""
try:
    import pandera.pandas as pa
except ImportError:  # anciennes versions de pandera
    import pandera as pa

from obs_sante.config import COUNTRIES, INDICATORS, PERCENT_INDICATORS


def _pourcentages_valides(df):
    return ~(df["indicateur"].isin(PERCENT_INDICATORS) & (df["valeur"] > 100))


SCHEMA = pa.DataFrameSchema(
    {
        "indicateur": pa.Column(str, pa.Check.isin(list(INDICATORS))),
        "iso3": pa.Column(str, pa.Check.isin(list(COUNTRIES))),
        "pays": pa.Column(str),
        "annee": pa.Column("int64", pa.Check.in_range(1990, 2100)),
        "valeur": pa.Column("float64", pa.Check.ge(0)),
        "borne_basse": pa.Column("float64", nullable=True),
        "borne_haute": pa.Column("float64", nullable=True),
    },
    checks=[pa.Check(_pourcentages_valides, error="couverture vaccinale > 100 %")],
    unique=["indicateur", "iso3", "annee"],
    strict=True,
)


def validate(df):
    """Lève une erreur pandera si les données ne respectent pas le schéma."""
    return SCHEMA.validate(df, lazy=True)
