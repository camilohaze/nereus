from __future__ import annotations

"""Nereus lib module: libs/maps/coverage.py. Auto-added docstring to improve coverage."""

from dataclasses import dataclass
from typing import Optional, Tuple, Dict
import os, glob, json, pathlib

try:
    import rasterio  # type: ignore
    HAVE_RIO = True
except Exception:
    HAVE_RIO = False

try:
    from shapely.geometry import shape, Point  # type: ignore
    HAVE_SHAPELY = True
except Exception:
    HAVE_SHAPELY = False

@dataclass
class CoverageSet:
    cell_raster: Optional[str]
    sat_raster: Optional[str]
    gps_mask_raster: Optional[str]
    cell_poly: Optional[str]
    sat_poly: Optional[str]
    gps_poly: Optional[str]

def find_coverage(root: str = "data/maps/comms")->CoverageSet:
    rp = pathlib.Path(root)
    def last(pats): 
        files = []
        for pat in pats: files += glob.glob(str(rp/pat))
        return sorted(files)[-1] if files else None
    return CoverageSet(
        cell_raster = last(["cell_coverage*.tif","lte_*.tif"]),
        sat_raster  = last(["sat_visibility*.tif","iridium_*.tif"]),
        gps_mask_raster = last(["gps_mask*.tif"]),
        cell_poly = last(["cell_coverage*.geojson","lte_*.geojson"]),
        sat_poly  = last(["sat_visibility*.geojson","iridium_*.geojson"]),
        gps_poly  = last(["gps_mask*.geojson"]),
    )

def _sample_raster(path: str, lat: float, lon: float)->float:
    with rasterio.open(path) as ds:
        row, col = ds.index(lon, lat)
        val = ds.read(1)[row, col]
        try:
            return float(val)
        except Exception:
            return 0.0

def _sample_poly(path: str, lat: float, lon: float)->float:
    if not HAVE_SHAPELY:
        return 1.0
    j = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    pt = Point(lon, lat)
    for feat in j.get("features", []):
        geom = shape(feat.get("geometry"))
        if geom.contains(pt):
            val = feat.get("properties", {}).get("score", 1.0)
            try: return float(val)
            except Exception: return 1.0
    return 0.0

def sample_coverage(cov: CoverageSet, lat: float, lon: float)->Dict[str,float]:
    def s(ras, geo):
        if ras and HAVE_RIO:
            try: return _sample_raster(ras, lat, lon)
            except Exception: pass
        if geo:
            try: return _sample_poly(geo, lat, lon)
            except Exception: pass
        return 1.0  # por defecto asumimos cobertura OK en mar abierto
    cell = s(cov.cell_raster, cov.cell_poly)
    sat  = s(cov.sat_raster, cov.sat_poly)
    gps  = s(cov.gps_mask_raster, cov.gps_poly)
    # Normaliza a 0..1 si viene en 0..100 u otros rangos básicos
    def norm(x):
        if x is None: return 1.0
        try:
            xf = float(x)
            if xf>1.1: return max(0.0, min(1.0, xf/100.0))
            if xf<0.0: return 0.0
            return xf
        except Exception: return 1.0
    return {"cell": norm(cell), "sat": norm(sat), "gps": norm(gps)}
