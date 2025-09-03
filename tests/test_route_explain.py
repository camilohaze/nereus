
from services.router_planner.explain import explain_choice

def test_explain_basic():
    routes = [
        [{"dist_nm":5.0},{"dist_nm":5.0}],
        [{"dist_nm":6.0},{"dist_nm":4.0}],
    ]
    env = {"wave_h":[1.0,1.2], "wind_kn":[10,12], "current_kn":[0.5,0.5]}
    out = explain_choice("C1", routes, env, speed_kn=9.0, battery_pct=60.0, distance_nm=10.0)
    assert "rationale" in out and "routes" in out["rationale"]
