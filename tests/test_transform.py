from obs_sante.transform.clean import COLUMNS, clean_gho


def test_colonnes_et_totaux(raw_gho):
    df = clean_gho(raw_gho)
    assert list(df.columns) == COLUMNS
    # la ligne "SEX_MLE" est exclue, seul le total deux sexes reste
    tcd_2000 = df[(df.iso3 == "TCD") & (df.annee == 2000)]
    assert len(tcd_2000) == 1 and tcd_2000.valeur.iloc[0] == 190.0


def test_doublons_manquants_hors_zone(raw_gho):
    df = clean_gho(raw_gho)
    assert not df.duplicated(["indicateur", "iso3", "annee"]).any()
    assert df.valeur.notna().all()
    assert "FRA" not in set(df.iso3)


def test_noms_de_pays(raw_gho):
    df = clean_gho(raw_gho)
    assert set(df.pays) == {"Tchad", "Sénégal"}
