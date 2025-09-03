
from services.router_planner.simulator import RouteSimulator
def test_segmented_env():
    sim = RouteSimulator("data/configs/routing_costs.yaml")
    routes = [
        [{"dist_nm": 5.0},{"dist_nm": 5.0}],
        [{"dist_nm": 6.0},{"dist_nm": 4.0}],
    ]
    envs = [
        {"wave_h":[0.5, 0.5], "wind_kn":[8, 8], "current_kn":[1.5, 1.5]},
        {"wave_h":[2.0, 2.0], "wind_kn":[25, 25], "current_kn":[0.0, 0.0]},
    ]
    res = sim.simulate_segmented(routes, envs, speed_kn=8.0)
    assert res["best_cost"]["route_idx"] == 0
