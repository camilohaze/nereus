
from services.energyd.planner import EnergyPlanner
def test_multiday_basic():
    p = EnergyPlanner("data/configs/energy_planner.yaml")
    res = p.plan(distance_nm=40.0, battery_pct=60.0,
                 inputs={"solar_forecast_kw":[0.3]*120, "wind_kn":[12]*120, "wave_h":[0.8]*120})
    assert "schedule" in res and res["eta_h"] > 0
