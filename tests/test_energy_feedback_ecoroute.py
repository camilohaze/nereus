
from services.energyd.feedback import EnergyFeedback
from services.router_planner.eco_route import EcoRoutePlanner

def test_feedback_factor_affects_weight():
    ef = EnergyFeedback("data/configs/energy_feedback.yaml")
    # Simular que medimos 20% más de energía que la predicción
    for _ in range(10):
        ef.update(predicted_energy_unit=1.0, measured_energy_unit=1.2)
    eco = EcoRoutePlanner()
    routes = [[{"dist_nm":5.0},{"dist_nm":5.0}], [{"dist_nm":6.0},{"dist_nm":4.0}]]
    env = {"wave_h":[0.5, 2.0], "wind_kn":[8, 25], "current_kn":[1.5, 0.0]}
    res = eco.choose_with_feedback(routes, env, speed_kn=8.0, battery_pct=60.0, distance_nm=10.0)
    assert res["feedback_factor"] >= 1.0
