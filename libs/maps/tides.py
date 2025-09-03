"""Nereus lib module: libs/maps/tides.py. Auto-added docstring to improve coverage."""

from typing import List, Dict
def tide_window(epoch:int, tide_table:List[Dict])->float:
    if not tide_table: return 1.0
    best=min(tide_table, key=lambda x: abs(int(x.get('t',0))-epoch))
    strength = float(best.get('strength',0.0))
    return 1.2 - 0.5*strength
