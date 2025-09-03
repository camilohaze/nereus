from __future__ import annotations


from dataclasses import dataclass
from typing import List, Tuple, Optional, Dict, Any
import math, glob, json, pathlib

import numpy as np
from libs.maps.coverage import find_coverage, sample_coverage
from libs.maps.geofence import penalty as geofence_penalty

try:
    import xarray as xr  # type: ignore
    HAVE_XR = True
except Exception:
    HAVE_XR = False

@dataclass
class FieldSet:
    currents: Optional[Any]  # xarray.Dataset con variables u,v en lat,lon,time
    waves: Optional[Any]     # xarray.Dataset con Hs (altura significativa), opc. Tp/Dir
    meta: Dict[str, Any]

def _open_latest(patterns: List[str]):
    files = []
    for pat in patterns:
        files += glob.glob(pat)
    files = sorted(files)
    return files[-1] if files else None

def load_fieldset(root:str="data/maps")->FieldSet:
    rootp = pathlib.Path(root)
    ds_cur = ds_wav = None
    meta = {}
    if HAVE_XR:
        # Corrientes (NetCDF/GRIB convertidos): intenta HYCOM/CMEMS (u,v)
        cur = _open_latest([str(rootp/"currents"/"*.nc"), str(rootp/"currents"/"*.grib"), str(rootp/"currents"/"*.grb2")])
        if cur:
            try:
                engine = "cfgrib" if cur.endswith((".grib",".grb2")) else None
                ds_cur = xr.open_dataset(cur, engine=engine) if engine else xr.open_dataset(cur)
                meta["currents_file"]=cur
            except Exception:
                ds_cur=None
        # Oleaje (WW3/WAM) Hs
        wav = _open_latest([str(rootp/"waves"/"*.nc"), str(rootp/"waves"/"*.grib"), str(rootp/"waves"/"*.grb2")])
        if wav:
            try:
                engine = "cfgrib" if wav.endswith((".grib",".grb2")) else None
                ds_wav = xr.open_dataset(wav, engine=engine) if engine else xr.open_dataset(wav)
                meta["waves_file"]=wav
            except Exception:
                ds_wav=None
    meta['coverage'] = find_coverage(str(rootp/'comms')).__dict__
    return FieldSet(currents=ds_cur, waves=ds_wav, meta=meta)

def _interp(ds, var: str, lat: float, lon: float, t_index: int=0)->float:
    # Selecciona valor más cercano (rápido y razonable para planificación)
    if ds is None: return float("nan")
    lat_name = 'latitude' if 'latitude' in ds.coords else ('lat' if 'lat' in ds.coords else None)
    lon_name = 'longitude' if 'longitude' in ds.coords else ('lon' if 'lon' in ds.coords else None)
    time_name = 'time' if 'time' in ds.coords else None
    if not lat_name or not lon_name:
        return float("nan")
    sel = {lat_name: lat, lon_name: lon}
    if time_name: sel[time_name] = ds.coords[time_name][t_index]
    try:
        val = ds[var].sel(sel, method='nearest').values
        return float(val)
    except Exception:
        return float("nan")

def sample_env(fs: FieldSet, lat: float, lon: float)->Dict[str,float]:
    u = _interp(fs.currents, 'u', lat, lon) if fs.currents is not None else float('nan')
    v = _interp(fs.currents, 'v', lat, lon) if fs.currents is not None else float('nan')
    hs = _interp(fs.waves, 'hs', lat, lon) if (fs.waves is not None and 'hs' in (fs.waves.data_vars.keys())) else ( _interp(fs.waves, 'swh', lat, lon) if fs.waves is not None else float('nan') )
    return {'u':u, 'v':v, 'hs':hs}

def cost_leg(p0: Tuple[float,float], p1: Tuple[float,float], fs: FieldSet, speed_kn: float, weights: Dict[str,float])->float:
    # Discretiza el tramo en N puntos y acumula costo = tiempo*(1 + penalizaciones)
    lat0, lon0 = p0; lat1, lon1 = p1
    # longitud aproximada de arco (Haversine simplificada)
    def hav(a,b):
        R=6371000.0
        la1,lo1 = math.radians(a[0]), math.radians(a[1])
        la2,lo2 = math.radians(b[0]), math.radians(b[1])
        dlat = la2-la1; dlon = lo2-lo1
        h = math.sin(dlat/2)**2 + math.cos(la1)*math.cos(la2)*math.sin(dlon/2)**2
        return 2*R*math.asin(math.sqrt(h))
    dist_m = hav(p0,p1)
    N = max(5, int(dist_m/2000))  # muestreo cada ~2 km
    cost = 0.0
    for i in range(N+1):
        f = i/float(N)
        lat = lat0*(1-f) + lat1*f
        lon = lon0*(1-f) + lon1*f
        env = sample_env(fs, lat, lon)
        cov = sample_coverage(find_coverage('data/maps/comms'), lat, lon)
        cov_cell = cov.get('cell',1.0); cov_sat = cov.get('sat',1.0); cov_gps = cov.get('gps',1.0)
        # componente de corriente a favor (+) o en contra (-)
        if not math.isnan(env['u']) and not math.isnan(env['v']):
            # rumbo del tramo
            brng = math.atan2(math.radians(lon1-lon0)*math.cos(math.radians((lat0+lat1)/2)), math.radians(lat1-lat0))
            cur_dir = math.atan2(env['v'], env['u'])
            cur_mag_ms = math.hypot(env['u'], env['v'])  # m/s
            assist = cur_mag_ms * math.cos(cur_dir - brng)  # m/s a favor
        else:
            assist = 0.0
        # ola: penaliza cuadráticamente con Hs
        hs = 0.0 if math.isnan(env['hs']) else env['hs']
        # costo incremental ~ tiempo local ponderado
        v_ms = speed_kn * 0.5144
        local_speed = max(0.2, v_ms + assist)  # evita 0
        dt = (dist_m/float(N+1)) / local_speed
        # pesos
        w_cur = float(weights.get('current', 0.5))
        w_wave = float(weights.get('wave', 0.5))
        w_cell = float(weights.get('comms_cell', 0.0))
        w_sat  = float(weights.get('comms_sat', 0.0))
        w_gps  = float(weights.get('comms_gps', 0.0))
        comms_pen = w_cell*(1.0-cov_cell) + w_sat*(1.0-cov_sat) + w_gps*(1.0-cov_gps)
        penalty = (w_wave * (hs/2.0)**2) - (w_cur * assist/v_ms) + comms_pen + geofence_penalty(lat,lon)
        cost += dt * (1.0 + penalty)
    return float(cost)

def _orthogonal_offsets(p0, p1, km: float)->Tuple[Tuple[float,float], Tuple[float,float]]:
    # calcula dos puntos a ±km ortogonales en el punto medio del tramo
    lat0, lon0 = map(math.radians, p0)
    lat1, lon1 = map(math.radians, p1)
    latm = (lat0+lat1)/2; lonm = (lon0+lon1)/2
    # rumbo del tramo
    brng = math.atan2(math.sin(lon1-lon0)*math.cos(lat1),
                      math.cos(lat0)*math.sin(lat1)-math.sin(lat0)*math.cos(lat1)*math.cos(lon1-lon0))
    ort = brng + math.pi/2.0
    R=6371.0  # km
    d = km/R
    latp = math.asin(math.sin(latm)*math.cos(d)+math.cos(latm)*math.sin(d)*math.cos(ort))
    lonp = lonm + math.atan2(math.sin(ort)*math.sin(d)*math.cos(latm), math.cos(d)-math.sin(latm)*math.sin(latp))
    latn = math.asin(math.sin(latm)*math.cos(d)+math.cos(latm)*math.sin(d)*math.cos(ort+math.pi))
    lonn = lonm + math.atan2(math.sin(ort+math.pi)*math.sin(d)*math.cos(latm), math.cos(d)-math.sin(latm)*math.sin(latn))
    return (math.degrees(latp), math.degrees(lonp)), (math.degrees(latn), math.degrees(lonn))

def alternatives(route: List[Tuple[float,float]], fs: FieldSet, base_speed_kn: float, k_offsets_km: float=5.0, variants: int=5)->Dict[str, Any]:
    # Genera hasta 'variants' rutas alternativas haciendo pequeños desvíos laterales por tramo
    weights_list = [
        {'current':0.8,'wave':0.2},
        {'current':0.6,'wave':0.4},
        {'current':0.5,'wave':0.5},
        {'current':0.4,'wave':0.6},
        {'current':0.2,'wave':0.8},
    ][:variants]
    outs=[]
    for w in weights_list:
        new = [route[0]]
        for i in range(len(route)-1):
            p0, p1 = route[i], route[i+1]
            # candidatos: recto, +offset, -offset en el punto medio
            mid = ((p0[0]+p1[0])/2.0, (p0[1]+p1[1])/2.0)
            offp, offn = _orthogonal_offsets(p0, p1, k_offsets_km)
            c_straight = cost_leg(p0,p1,fs,base_speed_kn,w)
            c_p = cost_leg(p0,offp,fs,base_speed_kn,w) + cost_leg(offp,p1,fs,base_speed_kn,w)
            c_n = cost_leg(p0,offn,fs,base_speed_kn,w) + cost_leg(offn,p1,fs,base_speed_kn,w)
            best = min([(c_straight, None),(c_p, offp),(c_n, offn)], key=lambda x:x[0])
            if best[1] is None:
                new.append(p1)
            else:
                new.append(best[1]); new.append(p1)
        cost = route_cost(new, fs, base_speed_kn, w)
        outs.append({'weights': w, 'route': new, 'cost': cost})
    return {'variants': outs, 'meta': fs.meta}


def route_cost(route, fs: FieldSet, speed_kn: float, weights: Dict[str,float])->float:
    c = 0.0
    for i in range(len(route)-1):
        c += cost_leg(route[i], route[i+1], fs, speed_kn, weights)
    return float(c)


def normalize_scores(variants):
    # menor costo -> mayor score; normaliza 0..1
    costs = [v.get('cost',0.0) for v in variants]
    if not costs: return [0.0]*len(variants)
    cmin, cmax = min(costs), max(costs)
    if abs(cmax-cmin)<1e-9:
        return [1.0]*len(variants)
    return [ (cmax-c)/(cmax-cmin) for c in costs ]
