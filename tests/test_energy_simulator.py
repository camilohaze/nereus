
from services.router_planner.simulator import RouteSimulator
def test_simulator_basic():
    sim = RouteSimulator("data/configs/routing_costs.yaml")
    routes = [
        [{"dist_nm": 5.0},{"dist_nm": 5.0}],
        [{"dist_nm": 6.0},{"dist_nm": 4.0}],
    ]
    env = {"wave_h":[0.5, 2.0], "wind_kn":[8, 25], "current_kn":[1.5, 0.0]}
    res = sim.simulate(routes, env, speed_kn=8.0)
    assert "results" in res and len(res["results"])==2
