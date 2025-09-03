
from fastapi import APIRouter, Body, HTTPException
import pathlib, json, yaml, time

router = APIRouter(prefix="/planner/swh", tags=["planner-swh"])

CFG = pathlib.Path('data/configs/planner_costs.yaml')
GRID = pathlib.Path('data/maps/sea_swh_grid.json')
ROUTE = pathlib.Path('data/runtime/current_route.geojson')

def _read_cfg():
    y = {}
    if CFG.exists():
        try: y = yaml.safe_load(CFG.read_text(encoding='utf-8')) or {}
        except Exception: y = {}
    return y

@router.get("/weight")
def get_weight():
    y = _read_cfg()
    w = (y.get('weights') or {}).get('swh', None)
    return {"weight": w}

@router.put("/weight")
def set_weight(body: dict = Body(...)):
    val = body.get('weight')
    if val is None: raise HTTPException(400, "weight requerido")
    y = _read_cfg()
    y.setdefault('weights', {})['swh'] = float(val)
    CFG.parent.mkdir(parents=True, exist_ok=True)
    CFG.write_text(yaml.safe_dump(y, sort_keys=False), encoding='utf-8')
    return {"ok": True, "weight": y['weights']['swh']}

@router.get("/grid")
def get_grid():
    if not GRID.exists():
        return {"features": [], "note": "no sea_swh_grid.json"}
    try:
        return json.loads(GRID.read_text(encoding='utf-8'))
    except Exception:
        raise HTTPException(500, "grid inválido")

@router.post("/preview_cost")
def preview_cost(body: dict = Body(...)):
    from libs.maps.swh_cost import swh_penalty
    path = body.get('path')
    if not path:
        # intentar ruta por defecto
        if ROUTE.exists():
            try:
                g = json.loads(ROUTE.read_text(encoding='utf-8'))
                # GeoJSON LineString
                coords = g.get('features',[{}])[0].get('geometry',{}).get('coordinates',[])
                path = [[lat,lon] for lon,lat in coords]
            except Exception:
                pass
    if not path: raise HTTPException(400, "proveer 'path' como [[lat,lon],...] o subir current_route.geojson")
    ps = []
    for lat,lon in path:
        try: ps.append(swh_penalty(float(lat), float(lon)))
        except Exception: ps.append(0.0)
    if not ps: raise HTTPException(400, "ruta vacía")
    avg = sum(ps)/len(ps)
    mx  = max(ps)
    return {"avg_penalty": avg, "max_penalty": mx, "n": len(ps)}


@router.get("/route_colored")
def route_colored():
    from libs.maps.swh_cost import swh_penalty
    y = _read_cfg()
    w = (y.get('weights') or {}).get('swh', 0.6)
    if not ROUTE.exists():
        return {"type":"FeatureCollection", "features": [], "note":"no current_route.geojson"}
    try:
        g = json.loads(ROUTE.read_text(encoding='utf-8'))
        coords = g.get('features',[{}])[0].get('geometry',{}).get('coordinates',[])
        feats = []
        for i in range(len(coords)-1):
            lon1, lat1 = coords[i][:2]
            lon2, lat2 = coords[i+1][:2]
            # punto medio para evaluar SWH local
            latm = (lat1+lat2)/2.0; lonm = (lon1+lon2)/2.0
            p = swh_penalty(latm, lonm)  # 0..~0.25
            sev = float(p)*float(w)
            feats.append({
                "type":"Feature",
                "geometry":{"type":"LineString", "coordinates":[[lon1,lat1],[lon2,lat2]]},
                "properties":{"penalty": float(p), "severity": float(sev), "i": i}
            })
        return {"type":"FeatureCollection", "features": feats}
    except Exception as e:
        return {"type":"FeatureCollection", "features": [], "error": str(e)}
