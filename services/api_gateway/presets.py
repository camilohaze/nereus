
from fastapi import APIRouter, Body
import json, pathlib
router = APIRouter(prefix="/mission", tags=["mission"])
ROOT = pathlib.Path("data/configs/mission_presets")
@router.get("/presets")
def list_presets():
    return {"presets":[{"name":p.stem,"path":str(p)} for p in ROOT.glob("*.json")]}
@router.post("/presets/apply")
def apply_preset(body: dict = Body(...)):
    name = body.get("name",""); p = ROOT/f"{name}.json"
    if not p.exists(): return {"ok": False, "error": "not found"}
    weights = json.loads(p.read_text(encoding="utf-8"))
    dst = pathlib.Path("data/configs/planner_weights.json"); dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(weights, indent=2), encoding="utf-8")
    return {"ok": True, "applied": name, "weights": weights}
