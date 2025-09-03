"""Nereus lib module: libs/maps/grids.py. Auto-added docstring to improve coverage."""

import pathlib, json, time
from dataclasses import dataclass
from typing import Optional, Tuple
try:
    import xarray as xr
except Exception:
    xr=None

CACHE = pathlib.Path("data/grids/cache"); CACHE.mkdir(parents=True, exist_ok=True)

@dataclass
class GridSample:
    u_kn: float=0.0; v_kn: float=0.0; wave_m: float=0.0; wind_kn: float=0.0

def _to_kn(ms: float)->float: return float(ms)*1.94384

def load_dataset(path:str):
    if xr is None: return None
    try:
        return xr.open_dataset(path)
    except Exception:
        return None

def sample(ds, x:float, y:float, t_idx:int=0)->GridSample:
    if ds is None: return GridSample()
    def _sel(var):
        try:
            v=ds[var]
            if "time" in v.dims: v=v.isel(time=t_idx)
            return float(v.interp(x=x,y=y,kwargs={'fill_value':"extrapolate"}).values)
        except Exception: return 0.0
    u=_sel('u'); v=_sel('v'); wave=_sel('wave'); wind=_sel('wind')
    return GridSample(_to_kn(u), _to_kn(v), float(wave), _to_kn(wind))

def cache_put(key:str, obj:dict):
    p=CACHE/(key+".json"); p.write_text(json.dumps(obj, indent=2), encoding="utf-8")

def cache_get(key:str)->Optional[dict]:
    p=CACHE/(key+".json")
    if p.exists(): 
        try: return json.loads(p.read_text(encoding="utf-8"))
        except Exception: return None
    return None
