from typing import List
from libs.contracts.mission_models import MissionPlan, Waypoint
import math

def greedy_alternative(plan: MissionPlan) -> MissionPlan:
    """Genera una ruta alternativa simple: ordena waypoints por ángulo polar desde el origen."""
    start = plan.waypoints[0]
    rest = plan.waypoints[1:]
    def angle(wp):
        return math.atan2(wp.lat-start.lat, wp.lon-start.lon)
    ordered = [start] + sorted(rest, key=angle)
    return MissionPlan(id=plan.id+"-alt", waypoints=ordered, constraints=plan.constraints)
