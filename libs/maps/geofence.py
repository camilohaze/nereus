"""Nereus lib module: libs/maps/geofence.py. Auto-added docstring to improve coverage."""

import json, pathlib
from shapely.geometry import shape, Point  # requiere shapely

ROOT = pathlib.Path("data/maps/geofences")

def load_polygons():
    polys=[]
    if not ROOT.exists(): return polys
    for f in ROOT.glob("*.geojson"):
        gj = json.loads(f.read_text(encoding="utf-8"))
        for feat in gj.get("features", []):
            polys.append(shape(feat.get("geometry")))
    return polys

def penalty(lat: float, lon: float)->float:
    pt = Point(lon, lat)
    for poly in load_polygons():
        if poly.contains(pt): return 1e3  # gran penalización
    return 0.0
