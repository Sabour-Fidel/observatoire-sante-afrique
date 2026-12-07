import pandas as pd
import pytest


@pytest.fixture
def raw_gho():
    """Extrait simulé de la réponse de l'API GHO."""
    return pd.DataFrame([
        {"IndicatorCode": "MDG_0000000007", "SpatialDim": "TCD", "TimeDim": 2000,
         "Dim1": "SEX_BTSX", "NumericValue": 190.0, "Low": 170.0, "High": 210.0},
        {"IndicatorCode": "MDG_0000000007", "SpatialDim": "TCD", "TimeDim": 2000,
         "Dim1": "SEX_MLE", "NumericValue": 200.0, "Low": None, "High": None},
        {"IndicatorCode": "MDG_0000000007", "SpatialDim": "TCD", "TimeDim": 2020,
         "Dim1": "SEX_BTSX", "NumericValue": 110.0, "Low": None, "High": None},
        {"IndicatorCode": "MDG_0000000007", "SpatialDim": "SEN", "TimeDim": 2000,
         "Dim1": "SEX_BTSX", "NumericValue": 130.0, "Low": None, "High": None},
        {"IndicatorCode": "MDG_0000000007", "SpatialDim": "SEN", "TimeDim": 2020,
         "Dim1": "SEX_BTSX", "NumericValue": 40.0, "Low": None, "High": None},
        {"IndicatorCode": "WHS4_100", "SpatialDim": "SEN", "TimeDim": 2020,
         "Dim1": None, "NumericValue": 91.0, "Low": None, "High": None},
        {"IndicatorCode": "WHS4_100", "SpatialDim": "SEN", "TimeDim": 2020,
         "Dim1": None, "NumericValue": 91.0, "Low": None, "High": None},  # doublon
        {"IndicatorCode": "WHS4_100", "SpatialDim": "TCD", "TimeDim": 2020,
         "Dim1": None, "NumericValue": None, "Low": None, "High": None},  # manquant
        {"IndicatorCode": "WHS4_100", "SpatialDim": "FRA", "TimeDim": 2020,
         "Dim1": None, "NumericValue": 96.0, "Low": None, "High": None},  # hors zone
    ])
