from obs_sante.config import INDICATORS, PERCENT_INDICATORS, THEMES

CLES = {"label", "unit", "theme", "higher_is_better"}


def test_chaque_indicateur_est_complet():
    for code, meta in INDICATORS.items():
        assert CLES <= set(meta), f"{code} : clés manquantes {CLES - set(meta)}"
        assert isinstance(meta["higher_is_better"], bool)


def test_themes_attendus():
    attendus = {"Paludisme", "Vaccination", "Maladies évitables", "Mortalité", "Contexte",
                "Violence", "Catastrophes", "Santé mentale"}
    assert set(THEMES) == attendus


def test_pourcentages_declares():
    assert PERCENT_INDICATORS, "aucun indicateur en pourcentage déclaré"
    for code in PERCENT_INDICATORS:
        assert INDICATORS[code]["unit"].startswith("%")
    # tout indicateur dont l'unité est un pourcentage doit être déclaré
    for code, meta in INDICATORS.items():
        if meta["unit"].startswith("%"):
            assert code in PERCENT_INDICATORS


def test_plus_de_vingt_indicateurs():
    assert len(INDICATORS) > 20
