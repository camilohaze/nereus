"""Nereus lib module: libs/navigation/contact_class.py. Auto-added docstring to improve coverage."""

def classify(mmsi:str|None, nav_status:int|None=None, ship_type:int|None=None)->str:
    t = ship_type or 0
    if 30 <= t < 40: return "fishing"
    if 60 <= t < 70: return "passenger"
    if 70 <= t < 80: return "cargo"
    if 80 <= t < 90: return "tanker"
    if 36 == t: return "sailing"
    return "unknown"
