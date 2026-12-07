import pytest

from obs_sante import analysis
from obs_sante.transform.clean import clean_gho

U5 = "MDG_0000000007"


def test_latest(raw_gho):
    last = analysis.latest(clean_gho(raw_gho), U5)
    assert set(last.annee) == {2020}
    assert last.iloc[0].pays == "Tchad"  # valeur la plus élevée en premier


def test_evolution(raw_gho):
    evo = analysis.evolution(clean_gho(raw_gho), U5, 2000, 2020)
    sen = evo[evo.iso3 == "SEN"].iloc[0]
    assert sen.variation_pct == pytest.approx((40 - 130) / 130 * 100)


def test_evolution_annee_absente(raw_gho):
    assert analysis.evolution(clean_gho(raw_gho), U5, 1990, 2020).empty


def test_mediane_regionale(raw_gho):
    med = analysis.mediane_regionale(clean_gho(raw_gho), U5)
    assert med.set_index("annee").loc[2020, "valeur"] == pytest.approx(75.0)
