from libs.energy.forecast_bridge import plan_with_forecast

def test_plan_with_forecast_nominal():
    wh, soc = plan_with_forecast(panel_watts=50.0, n_panels=6, eff=1.0, load_w=500.0, batt_wh=15000.0, soc_now=80.0)
    assert wh > 0
    assert 0.0 <= soc <= 100.0
