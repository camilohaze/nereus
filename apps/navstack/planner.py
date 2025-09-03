from typing import Tuple, Dict, List
from libs.utils.geo import simple_route

class Planner:
    def __init__(self):
        self.weights = {"time_cost":1.0,"energy_cost":1.0,"risk_cost":1.0,"wave_cost":1.0}

    def set_weights(self, w: Dict): self.weights.update(w)

    def candidates(self, start:Tuple[float,float], goal:Tuple[float,float], k=5)->List[Dict]:
        bends = [0.0, 0.05, -0.05, 0.1, -0.1]
        return [simple_route(start, goal, b) for b in bends[:k]]
