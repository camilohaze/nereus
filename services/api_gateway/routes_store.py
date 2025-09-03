
from fastapi import APIRouter, Body, HTTPException
from typing import Dict, Any, List
import pathlib, json, time

router = APIRouter(prefix="/routes", tags=["routes"])
ROOT = pathlib.Path("data/maps/routes"); ROOT.mkdir(parents=True, exist_ok=True)

@router.get("/list")
def list_routes()->List[str]:
    return sorted([p.stem for p in ROOT.glob("*.geojson")])

@router.get("/{name}")
def get_route(name: str)->Dict[str,Any]:
    p = ROOT/f"{name}.geojson"
    if not p.exists(): raise HTTPException(status_code=404, detail="No existe")
    return json.loads(p.read_text(encoding="utf-8"))

@router.post("/save")
def save_route(body: Dict[str,Any] = Body(...))->Dict[str,Any]:
    name = (body.get("name") or f"route_{int(time.time())}").strip()
    gj = body.get("geojson")
    if not gj: raise HTTPException(status_code=400, detail="geojson requerido")
    p = ROOT/f"{name}.geojson"
    p.write_text(json.dumps(gj, ensure_ascii=False), encoding="utf-8")
    return {"ok": True, "name": name}

@router.delete("/{name}")
def delete_route(name: str)->Dict[str,Any]:
    p = ROOT/f"{name}.geojson"
    if not p.exists(): raise HTTPException(status_code=404, detail="No existe")
    p.unlink()
    return {"ok": True}
