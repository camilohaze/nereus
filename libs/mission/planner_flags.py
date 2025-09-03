"""Nereus lib module: libs/mission/planner_flags.py. Auto-added docstring to improve coverage."""

from .loiter_window import decide_loiter
from libs.navigation.sea_state_predictor import SeaStatePredictor
PRED = SeaStatePredictor()

def planner_tick_flags(current_ss:int)->dict:
    return {"loiter": decide_loiter(PRED, current_ss)}
