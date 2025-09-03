
from services.router_planner.eco_route import EcoRoutePlanner
def test_eco_pick():
    eco = EcoRoutePlanner()
    routes = [
        [{"dist_nm": 5.0},{"dist_nm": 5.0}],
        [{"dist_nm": 6.0},{"dist_nm": 4.0}],
    ]
    env = {"wave_h":[0.5, 2.0], "wind_kn":[8, 25], "current_kn":[1.5, 0.0], "solar_kw":[0.3]*120}
    res = eco.choose(routes, env, speed_kn=8.0, battery_pct=60.0, distance_nm=10.0)
    assert "pick" in res and len(res["routes"])==2
