
from fastapi import APIRouter, Body, HTTPException
import yaml, pathlib, json

router = APIRouter(prefix="/docking/config", tags=["docking-config"])
CFG_P = pathlib.Path("data/configs/docking.yaml")

@router.get("")
def get_cfg():
    return yaml.safe_load(CFG_P.read_text(encoding="utf-8"))

@router.post("")
def set_cfg(body: dict = Body(...)):
    if not isinstance(body, dict):
        raise HTTPException(status_code=400, detail="json inválido")
    # Carga actual y mezcla superficial (simple y segura)
    cur = yaml.safe_load(CFG_P.read_text(encoding="utf-8"))
    cur.update(body)
    CFG_P.write_text(yaml.safe_dump(cur, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return {"ok": True, "saved": body}
