import requests

from obs_sante.ingestion import who_gho


class FakeResponse:
    def __init__(self, payload=None, status=200):
        self.payload = payload or {}
        self.status_code = status

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(response=self)

    def json(self):
        return self.payload


ROWS = [
    {"SpatialDim": "TCD", "TimeDim": 2020, "NumericValue": 1.0},
    {"SpatialDim": "FRA", "TimeDim": 2020, "NumericValue": 2.0},
]


def test_filtre_encode_sans_plus():
    assert "+" not in who_gho.COUNTRY_FILTER
    assert "%20" in who_gho.COUNTRY_FILTER


def test_fetch_filtre_les_pays(monkeypatch):
    appels = []

    def fake_get(url, timeout, headers):
        appels.append(url)
        return FakeResponse({"value": ROWS})

    monkeypatch.setattr(who_gho.requests, "get", fake_get)
    df = who_gho.fetch_indicator("WHS4_100", ["TCD"])
    assert appels[0].startswith(f"{who_gho.GHO_API}/WHS4_100?$filter=")
    assert list(df.SpatialDim) == ["TCD"]
    assert df.IndicatorCode.iloc[0] == "WHS4_100"


def test_repli_sans_filtre_si_400(monkeypatch):
    appels = []

    def fake_get(url, timeout, headers):
        appels.append(url)
        if "$filter" in url:
            return FakeResponse(status=400)
        return FakeResponse({"value": ROWS})

    monkeypatch.setattr(who_gho.requests, "get", fake_get)
    df = who_gho.fetch_indicator("WHS4_100", ["TCD"])
    assert len(appels) == 2 and "$filter" not in appels[1]
    assert len(df) == 1


def test_pagination(monkeypatch):
    pages = {
        "p1": {"value": ROWS[:1], "@odata.nextLink": "p2"},
        "p2": {"value": [{"SpatialDim": "SEN", "TimeDim": 2020, "NumericValue": 3.0}]},
    }

    def fake_get(url, timeout, headers):
        return FakeResponse(pages["p2"] if url == "p2" else pages["p1"])

    monkeypatch.setattr(who_gho.requests, "get", fake_get)
    df = who_gho.fetch_indicator("WHS4_100", ["TCD", "SEN"])
    assert set(df.SpatialDim) == {"TCD", "SEN"}
