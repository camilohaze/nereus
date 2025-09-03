
from services.router_planner.eco_route import EcoRoutePlanner
def test_online_realtime_path():
    eco = EcoRoutePlanner()
    routes = [[{"dist_nm":5.0},{"dist_nm":5.0}],[{"dist_nm":6.0},{"dist_nm":4.0}]]
    env = {"wave_h":[2.2, 2.0], "wind_kn":[24, 23], "current_kn":[0.5, 0.5]}  # mar duro
    res = eco.choose_online_realtime("C2", routes, env, speed_kn=10.0, battery_pct=60.0, distance_nm=10.0)
    assert "sea_speed_cap" in res and res["sea_speed_cap"] <= 10.0
