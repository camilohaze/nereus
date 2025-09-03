
from fastapi import APIRouter, Body, HTTPException
import json, pathlib, yaml
from typing import List, Tuple, Any, Dict
from services.route_planner_qgis.energy_wave_planner import load_fieldset, alternatives, normalize_scores

router = APIRouter(prefix="/planner", tags=["planner-energy"])
OUT = pathlib.Path("data/runtime/alt_routes.geojson")

def _norm_route(body)->List[Tuple[float,float]]:
    if isinstance(body, dict) and 'coordinates' in body:
        # GeoJSON LineString
        coords = body['coordinates']
        return [(float(lat), float(lon)) for lon, lat in coords] if (isinstance(coords, list) and len(coords)>1) else []
    elif isinstance(body, dict) and 'route' in body:
        return [(float(p['lat']), float(p['lon'])) for p in body['route']]
    elif isinstance(body, list):
        return [(float(p[0]), float(p[1])) for p in body]
    return []

@router.post("/energy_routes")
def build_energy_routes(body: Dict[str, Any] = Body(...)):
    route = _norm_route(body.get('route', body))
    if len(route)<2:
        raise HTTPException(400, "route inválida: se requieren al menos 2 puntos (lat,lon)")
    speed_kn = float(body.get('speed_kn', 1.5))
    offsets_km = float(body.get('offset_km', 5.0))
    variants = int(body.get('variants', 5))
    w_cell = float(body.get('w_cell', 0.0))
    w_sat  = float(body.get('w_sat', 0.0))
    w_gps  = float(body.get('w_gps', 0.0))
    fs = load_fieldset("data/maps")
    alts = alternatives(route, fs, speed_kn, k_offsets_km=offsets_km, variants=variants)
    # Exportar GeoJSON MultiLineString con propiedades de pesos
    features = []
    def to_coords(rt): return [[p[1], p[0]] for p in rt]
    scores = normalize_scores(alts['variants'])
    for i, v in enumerate(alts['variants']):
        features.append({
            "type":"Feature",
            "properties":{"variant": i+1, **v['weights'], "cost": v.get('cost',0.0), "score": float(scores[i])},
            "geometry":{"type":"LineString","coordinates": to_coords(v['route'])}
        })
    gj = {"type":"FeatureCollection", "features": features, "meta": alts.get('meta',{}), "scores": scores}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(gj, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"ok": True, "variants": len(features), "outfile": str(OUT), "meta": alts.get('meta',{})}
