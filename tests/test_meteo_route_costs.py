
from services.router_planner.cost_fields import MeteoCost
def test_cost_fields_basic():
    mc = MeteoCost("data/configs/routing_costs.yaml")
    c1 = mc.edge_cost(base_dist_nm=10.0, speed_kn=8.0, wave_h=0.5, wind_kn=8.0, current_kn=1.5)
    c2 = mc.edge_cost(base_dist_nm=10.0, speed_kn=8.0, wave_h=2.0, wind_kn=25.0, current_kn=0.0)
    assert c1 < c2
