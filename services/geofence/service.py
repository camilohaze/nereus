from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
import json, os

router = APIRouter(prefix="/geofence", tags=["geofence"])
CFG = "data/configs/geofences.json"

class GeoJSON(BaseModel):
    geojson: Dict[str, Any]

@router.get("/active")
def active():
    if not os.path.exists(CFG): return {"geojson": None}
    return {"geojson": json.load(open(CFG,'r',encoding='utf-8'))}

@router.post("/update")
def update(g: GeoJSON):
    try:
        os.makedirs("data/configs", exist_ok=True)
        json.dump(g.geojson, open(CFG,'w',encoding='utf-8'))
        return {"ok":True}
    except Exception as e:
        raise HTTPException(400, str(e))
