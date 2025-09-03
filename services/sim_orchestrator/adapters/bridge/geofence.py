
import json
def _point_in_poly(lat, lon, poly):
    x=lon; y=lat; inside=False; n=len(poly)
    for i in range(n):
        x1,y1 = poly[i-1][0], poly[i-1][1]; x2,y2 = poly[i][0], poly[i][1]
        cond = ((y1>y)!=(y2>y)) and (x < (x2-x1)*(y-y1)/(y2-y1+1e-12)+x1)
        if cond: inside = not inside
    return inside
def validate_geofence_file(path:str):
    data=json.load(open(path,"r",encoding="utf-8"))
    if data.get("type")=="FeatureCollection":
        feats=data.get("features",[]); 
        if not feats: raise ValueError("empty FeatureCollection")
        geom=feats[0]["geometry"]
    else:
        geom=data.get("geometry", data)
    if geom.get("type")!="Polygon": raise ValueError("geofence must be Polygon")
    coords=geom["coordinates"][0]
    if len(coords)<4: raise ValueError("polygon needs at least 4 coords")
    return coords, lambda lat,lon: _point_in_poly(lat,lon,coords)


def precheck_route_against_restricted(waypoints, restricted_path: str) -> bool:
    """Best-effort: si shapely está disponible, verifica intersección de la línea de ruta con polígonos 'deny'.
    Retorna True si NO hay intersección (OK), False si detecta cruce con deny.
    """
    try:
        from shapely.geometry import shape, LineString
        import json, pathlib
        rp = pathlib.Path(restricted_path)
        if not rp.exists(): return True
        gj = json.loads(rp.read_text(encoding='utf-8'))
        line = LineString([(wp['x_nm'], wp['y_nm']) for wp in waypoints])
        feats = gj['features'] if 'features' in gj else []
        for f in feats:
            props = f.get('properties', {}) or {}
            policy = (props.get('policy') or props.get('type') or '').lower()
            if policy in ('deny','military','restricted','park','no_go'):
                poly = shape(f['geometry'])
                if line.intersects(poly): return False
        return True
    except Exception:
        return True
