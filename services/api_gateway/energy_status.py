
from fastapi import APIRouter, Body, HTTPException
import pathlib, json, yaml

router = APIRouter(prefix="/energy", tags=["energy-status"])
STATUS_P = pathlib.Path("data/runtime/energy_status.json")
CFG_P = pathlib.Path("data/configs/energy.yaml")

@router.get("/status")
def status():
    if not STATUS_P.exists():
        raise HTTPException(status_code=404, detail="sin status")
    return json.loads(STATUS_P.read_text(encoding="utf-8"))

@router.get("/strategy")
def get_strategy():
    if not CFG_P.exists(): return {"strategy":"auto"}
    cfg = yaml.safe_load(CFG_P.read_text(encoding="utf-8"))
    return {"strategy": cfg.get("strategy","auto")}

@router.post("/strategy")
def set_strategy(body: dict = Body(...)):
    if not isinstance(body, dict): raise HTTPException(400, "json inválido")
    strategy = str(body.get("strategy","auto")).lower()
    if strategy not in ("auto","sprint","ahorro"):
        raise HTTPException(400, "strategy inválida")
    cfg = yaml.safe_load(CFG_P.read_text(encoding="utf-8")) if CFG_P.exists() else {}
    cfg["strategy"] = strategy
    CFG_P.write_text(yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return {"ok": True, "strategy": strategy}
