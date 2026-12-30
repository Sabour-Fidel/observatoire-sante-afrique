import pandas as pd

from obs_sante import catalogue

INDICATEURS = pd.DataFrame({
    "IndicatorCode": ["A1", "A2", "A3", "A4", "A5"],
    "IndicatorName": [
        "Intimate partner violence in the previous 12 months",
        "Suicide mortality rate (per 100 000 population)",
        "Measles immunization coverage",
        "Violence and mental health survey",  # concerne deux thèmes
        "Life expectancy at birth",
    ],
})


def test_theme_par_mots_cles_insensible_a_la_casse():
    res = catalogue.find_candidates(INDICATEURS).set_index("code")["theme"]
    assert res["A1"] == "Violence"
    assert res["A2"] == "Santé mentale"
    assert res["A3"] == "Vaccination"
    assert "A5" not in res.index


def test_un_indicateur_n_apparait_qu_une_fois():
    res = catalogue.find_candidates(INDICATEURS)
    assert not res["code"].duplicated().any()
    assert res.set_index("code").loc["A4", "theme"] == "Violence"  # premier thème gagnant


def test_profil_avec_total(monkeypatch):
    brut = pd.DataFrame({
        "SpatialDim": ["TCD", "TCD", "SEN", "SEN"],
        "TimeDim": [2010, 2020, 2015, 2015],
        "Dim1": ["SEX_BTSX", "SEX_MLE", "SEX_BTSX", "SEX_FMLE"],
        "Dim2": [None, None, None, None],
    })
    monkeypatch.setattr(catalogue, "fetch_indicator", lambda code, pays: brut)
    p = catalogue.profile_indicator("X")
    assert p["utilisable_en_l_etat"] is True
    assert p["pays_couverts"] == 2
    assert (p["annee_min"], p["annee_max"]) == (2010, 2015)
    assert p["n_lignes"] == 2
    assert "SEX_MLE" in p["dim1_valeurs"]


def test_profil_sans_total_signale_clean_a_adapter(monkeypatch):
    brut = pd.DataFrame({
        "SpatialDim": ["TCD", "SEN"], "TimeDim": [2019, 2019],
        "Dim1": ["AGEGROUP_YEARS15-49", "AGEGROUP_YEARS15-49"], "Dim2": [None, None],
    })
    monkeypatch.setattr(catalogue, "fetch_indicator", lambda code, pays: brut)
    p = catalogue.profile_indicator("X")
    assert p["utilisable_en_l_etat"] is False
    assert "clean_gho" in p["remarque"]
    assert "AGEGROUP_YEARS15-49" in p["dim1_valeurs"]


def test_profil_indicateur_vide(monkeypatch):
    monkeypatch.setattr(catalogue, "fetch_indicator", lambda code, pays: pd.DataFrame())
    p = catalogue.profile_indicator("X")
    assert p["pays_couverts"] == 0 and p["utilisable_en_l_etat"] is False
