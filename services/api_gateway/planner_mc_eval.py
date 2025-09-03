
from fastapi import APIRouter, Body, HTTPException
from typing import Any, Dict, List, Tuple
from services.route_planner_qgis.mc_eval import eval_route_stats

router = APIRouter(prefix="/planner", tags=["planner-mc-eval"])

def _norm(body)->List[List[Tuple[float,float]]]:
    routes = body.get('routes')
    if not isinstance(routes, list): return []
    out=[]
    for r in routes:
        if isinstance(r, dict) and 'geometry' in r:
            coords = r['geometry'].get('coordinates') or []
            # GeoJSON LineString [lon,lat]
            out.append([(float(lat), float(lon)) for lon,lat in coords])
        elif isinstance(r, list) and len(r)>=2:
            out.append([(float(p[0]), float(p[1])) for p in r])
    return out

@router.post("/mc_eval")
def mc_eval(body: Dict[str,Any] = Body(...)):
    routes = _norm(body)
    if not routes: raise HTTPException(400, "routes inválidas")
    speed = float(body.get('speed_kn', 1.5))
    N     = int(body.get('N', 100))
    stats=[]
    for idx, rt in enumerate(routes):
        s = eval_route_stats(rt, speed, N=N)
        s['variant']=idx+1
        stats.append(s)
    # ordenar por mean_cost ascendente
    stats.sort(key=lambda x: x['mean_cost'])
    return {"speed_kn": speed, "N": N, "stats": stats}
