
from services.router_planner.eco_route import EcoRoutePlanner
def test_eco_segmented_pick():
    eco = EcoRoutePlanner()
    routes = [
        [{"dist_nm": 5.0},{"dist_nm": 5.0}],
        [{"dist_nm": 6.0},{"dist_nm": 4.0}],
    ]
    envs = [
        {"wave_h":[0.5, 0.5], "wind_kn":[8, 8], "current_kn":[1.5, 1.5]},
        {"wave_h":[2.0, 2.0], "wind_kn":[25, 25], "current_kn":[0.0, 0.0]},
    ]
    res = eco.choose_segmented(routes, envs, speed_kn=8.0, battery_pct=60.0, distance_nm=10.0)
    assert "pick" in res and res["best"]["route_idx"]==0
