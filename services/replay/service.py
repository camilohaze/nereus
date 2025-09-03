from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import Dict, Any, List
import os, json, time

router = APIRouter(prefix="/replay", tags=["replay"])
BASE = "data/replay"
os.makedirs(BASE, exist_ok=True)

@router.post("/upload")
async def upload(log: UploadFile = File(...)):
    if not log.filename.endswith(".jsonl"): raise HTTPException(400, "expect .jsonl")
    path = os.path.join(BASE, f"{int(time.time())}_{log.filename}")
    with open(path, "wb") as f:
        f.write(await log.read())
    return {"ok":True, "path": path}

@router.get("/timeline")
def timeline()->Dict[str,Any]:
    # lee último jsonl
    files = sorted([os.path.join(BASE,f) for f in os.listdir(BASE) if f.endswith(".jsonl")])
    if not files: return {"events":[]}
    path = files[-1]
    ev=[]; 
    with open(path,"r",encoding="utf-8") as f:
        for line in f:
            try: ev.append(json.loads(line))
            except Exception: pass
    return {"events": ev}

@router.post("/whatif")
def whatif(weights: Dict[str,float]):
    # demo: devuelve pesos y timestamp; planner real puede re-calcular fuera
    return {"ok":True, "weights": weights, "ts": time.time()}
