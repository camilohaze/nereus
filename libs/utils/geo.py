"""Nereus lib module: libs/utils/geo.py. Auto-added docstring to improve coverage."""
from typing import List, Tuple, Dict
def simple_route(start:Tuple[float,float], goal:Tuple[float,float], bend=0.0)->Dict:
    # Genera una polilínea geojson con curvatura ligera (bend)
    x0,y0=start; x1,y1=goal
    xm,ym=(x0+x1)/2,(y0+y1)/2
    xm+=bend*(y1-y0); ym-=bend*(x1-x0)
    coords=[[x0,y0],[xm,ym],[x1,y1]]
    return {"type":"Feature","geometry":{"type":"LineString","coordinates":coords},"properties":{}}
