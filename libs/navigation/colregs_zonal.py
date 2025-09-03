"""Nereus lib module: libs/navigation/colregs_zonal.py. Auto-added docstring to improve coverage."""
from typing import Dict, Any, Tuple

ZONES = [
    {"name":"TSS_demo","bbox":(-81, 9, -79, 11), "cpaK":1.3, "tcpaK":1.2},
    {"name":"PORT_demo","bbox":(-76, 3, -74, 5), "cpaK":1.5, "tcpaK":1.4}
]

def in_bbox(lon: float, lat: float, bbox: Tuple[float,float,float,float]) -> bool:
    x0,y0,x1,y1 = bbox
    return (x0<=lon<=x1) and (y0<=lat<=y1)

def multipliers(lat: float, lon: float) -> Dict[str,float]:
    for z in ZONES:
        if in_bbox(lon, lat, z["bbox"]):
            return {"cpaK": z["cpaK"], "tcpaK": z["tcpaK"], "zone": z["name"]}
    return {"cpaK": 1.0, "tcpaK": 1.0, "zone": "GEN"}
