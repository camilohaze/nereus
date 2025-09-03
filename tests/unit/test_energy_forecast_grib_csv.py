from libs.energy.forecast_grib import forecast_pv_wh_real
def test_forecast_from_csv(tmp_path, monkeypatch):
    wh = forecast_pv_wh_real(panel_watts=50.0, n_panels=6, eff=0.9, series=None)
    assert wh > 0.0
