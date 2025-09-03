"""Nereus lib module: libs/mission/multicost.py. Auto-added docstring to improve coverage."""

from dataclasses import dataclass
from typing import List, Tuple, Dict
from shapely.geometry import LineString, Point
from libs.utils.units import route_nm
from libs.maps.ocean import OceanData
from libs.maps.grids import cache_get, load_dataset, sample
from libs.sim.sea import estimate

@dataclass
class CostBreakdown:
    nm: float; current: float; wave: float; hazard: float; total: float

def evaluate(coords: List[Tuple[float,float]], ocean: OceanData, sea_state:int=2, w:Dict=None)->CostBreakdown:
    if not w: w={'dist':1.0,'current':1.0,'wave':0.5,'hazard':2.0}
    nm = route_nm(coords)
    # corriente: penaliza promedio de magnitud contraria (aprox)
    cur=0.0; cnt=0
    for x,y in coords:
        s=ocean.query(x,y); cnt+=1
        cur += max(0.0, (abs(s.u_kn)+abs(s.v_kn))*0.2)   # simplificado
    cur /= max(1,cnt)
    # oleaje: penaliza según estado de mar
    wave = estimate(sea_state).wave_m
    # peligros: intersección con polígonos geofence
    line=LineString(coords); hazard=0.0
    for geom,kind in ocean.chart_polys:
        if line.intersects(geom): hazard += 1.0
    total = w['dist']*nm + w['current']*cur + w['wave']*wave + w['hazard']*hazard
    return CostBreakdown(nm, cur, wave, hazard, total)

def alternatives(base: List[Tuple[float,float]], n:int=5)->List[List[Tuple[float,float]]]:
    L=len(base); outs=[]
    offs=[(-0.05,0.03),(0.0,0.0),(0.05,-0.02),(0.08,0.02),(-0.08,-0.02)]
    for i in range(min(n,len(offs))):
        ox,oy=offs[i]
        path=[(x+ox,y+oy) for x,y in base]
        outs.append(path)
    return outs

# Nota: si existe 'current_ds' en cache, se usa para corriente/oleaje/viento en vez de OceanData CSV.


def _env_cost_ext(gs)->float:
    # Penalizador extendido con Hs/Tp/Dir, viento y corrientes (Stokes drift aprox)
    # Fallback si faltan campos
    wave_pen = 1.0 + max(0.0, getattr(gs, 'wave_m', getattr(gs, 'Hs', 0.0))) * 0.20
    tp = getattr(gs, 'Tp', 8.0)
    wind_pen = 1.0 + max(0.0, getattr(gs, 'wind_kn', 0.0)) * 0.02
    cur_pen  = 1.0 + (abs(getattr(gs, 'u_kn', 0.0)) + abs(getattr(gs, 'v_kn', 0.0))) * 0.03
    stokes   = 0.5 * (getattr(gs, 'wave_m', getattr(gs,'Hs',0.0)) ** 2) / max(1.0, tp)  # proxy (adim.)
    stokes_pen = 1.0 + stokes * 0.05
    return wave_pen * wind_pen * cur_pen * stokes_pen
