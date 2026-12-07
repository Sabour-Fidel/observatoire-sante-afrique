from obs_sante.ingestion import who_gho


class FakeResponse:
    def raise_for_status(self):
        pass

    def json(self):
        return {"value": [{"SpatialDim": "TCD", "TimeDim": 2020, "NumericValue": 1.0}]}


def test_filtre_odata():
    f = who_gho.build_filter(["TCD", "SEN"])
    assert f == "SpatialDimType eq 'COUNTRY' and (SpatialDim eq 'TCD' or SpatialDim eq 'SEN')"


def test_fetch_indicator(monkeypatch):
    appels = {}

    def fake_get(url, params, timeout):
        appels["url"] = url
        return FakeResponse()

    monkeypatch.setattr(who_gho.requests, "get", fake_get)
    df = who_gho.fetch_indicator("WHS4_100", ["TCD"])
    assert appels["url"].endswith("/WHS4_100")
    assert df.IndicatorCode.iloc[0] == "WHS4_100"
