
from fastapi import APIRouter, Body, HTTPException
from typing import Any, Dict, List, Tuple
from services.route_planner_qgis.mc_planner import mc_alternatives

router = APIRouter(prefix="/planner", tags=["planner-mc"])

def _norm_route(body)->List[Tuple[float,float]]:
    if isinstance(body, dict) and 'route' in body:
        return [(float(p['lat']), float(p['lon'])) for p in body['route']]
    elif isinstance(body, list):
        return [(float(p[0]), float(p[1])) for p in body]
    return []

@router.post("/mc")
def mc(body: Dict[str, Any] = Body(...)):
    rt = _norm_route(body.get('route', body))
    if len(rt)<2: raise HTTPException(400, "route inválida")
    speed = float(body.get('speed_kn', 1.5))
    N = int(body.get('N', 50))
    out = mc_alternatives(rt, speed, N=N)
    return out
