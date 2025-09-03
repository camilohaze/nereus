"""Nereus lib module: libs/geo/geofence.py. Auto-added docstring to improve coverage."""

from shapely.geometry import LineString
def violates(line: LineString, hazard_polys)->bool:
    for geom,kind in hazard_polys:
        if line.intersects(geom): return True
    return False
