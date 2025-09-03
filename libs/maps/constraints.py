import json
from typing import List, Dict, Any, Optional, Tuple

def load_constraints(geojson_text: str) -> Dict[str, Any]:
    """Carga GeoJSON (FeatureCollection o Polygon/MultiPolygon) a una estructura lista para ray-casting."""
    data = json.loads(geojson_text)
    if data.get("type") == "FeatureCollection":
        polys = []
        for f in data.get("features", []):
            geom = f.get("geometry", {})
            if geom.get("type") in ("Polygon","MultiPolygon"):
                polys.append(geom)
        return {"type":"FeatureCollection","polys": polys}
    elif data.get("type") in ("Polygon","MultiPolygon"):
        return {"type":"FeatureCollection","polys":[data]}
    else:
        return {"type":"FeatureCollection","polys":[]}

def _ring_contains_point(ring: List[List[float]], lon: float, lat: float) -> bool:
    # Even-odd rule for lon/lat ring
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        intersect = ((yi > lat) != (yj > lat)) and (lon < (xj - xi) * (lat - yi) / (yj - yi + 1e-12) + xi)
        if intersect:
            inside = not inside
        j = i
    return inside

def _polygon_contains(lon: float, lat: float, coords: List) -> bool:
    # coords: [outer, hole1, hole2, ...]
    if not coords:
        return False
    if not _ring_contains_point(coords[0], lon, lat):
        return False
    for hole in coords[1:]:
        if _ring_contains_point(hole, lon, lat):
            return False
    return True

def _multi_polygon_contains(lon: float, lat: float, mcoords: List) -> bool:
    for poly in mcoords:
        if _polygon_contains(lon, lat, poly):
            return True
    return False

def classify_point(lon: float, lat: float, constraints: Dict[str, Any]) -> str:
    """Devuelve 'no-go' si el punto cae dentro de algún polígono, de lo contrario 'ok'."""
    for geom in constraints.get("polys", []):
        t = geom.get("type")
        coords = geom.get("coordinates", [])
        if t == "Polygon" and _polygon_contains(lon, lat, coords):
            return "no-go"
        if t == "MultiPolygon" and _multi_polygon_contains(lon, lat, coords):
            return "no-go"
    return "ok"
