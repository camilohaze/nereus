
from fastapi import APIRouter, Body
import pathlib, yaml
from libs.risk.detectability import score_point, score_route

router = APIRouter(prefix="/detect", tags=["detectability"])
CFG  = pathlib.Path('data/configs/detectability.yaml')

@router.get("/config")
def get_cfg():
    return CFG.read_text(encoding='utf-8') if CFG.exists() else ""

@router.put("/config")
def put_cfg(body: dict = Body(...)):
    txt = body.get('yaml')
    if not isinstance(txt, str): return {"ok": False, "error": "yaml requerido"}
    CFG.parent.mkdir(parents=True, exist_ok=True)
    CFG.write_text(txt, encoding='utf-8')
    return {"ok": True}

@router.post("/score")
def post_score(context: dict = Body(None)):
    return score_point(context or {})

@router.post("/score_route")
def post_score_route(body: dict = Body(None)):
    pts = None
    if body and 'path' in body: pts = body['path']
    return score_route(pts)


@router.get("/route_colored")
def route_colored():
    import json, pathlib
    from libs.risk.detectability import score_point
    ROUTE= pathlib.Path('data/runtime/current_route.geojson')
    if not ROUTE.exists():
        return {"type":"FeatureCollection","features":[],"note":"no current_route.geojson"}
    try:
        g = json.loads(ROUTE.read_text(encoding='utf-8'))
        coords = g.get('features',[{}])[0].get('geometry',{}).get('coordinates',[])
        feats=[]
        for i in range(len(coords)-1):
            lon1, lat1 = coords[i][:2]; lon2, lat2 = coords[i+1][:2]
            # por ahora mismo contexto global; hook futuro: contexto por celda
            s = score_point().get('score',0.0)
            feats.append({
                "type":"Feature",
                "geometry":{"type":"LineString","coordinates":[[lon1,lat1],[lon2,lat2]]},
                "properties":{"detect_score": float(s), "i": i}
            })
        return {"type":"FeatureCollection","features":feats}
    except Exception as e:
        return {"type":"FeatureCollection","features":[],"error":str(e)}
