from fastapi import APIRouter, HTTPException, Request
import os, json, random, httpx

router = APIRouter()

AIS_URL = os.getenv("AIS_URL","http://service_ais:18001")
FORECAST_URL = os.getenv("FORECAST_URL","http://service_forecast:18002")
CANARY_FILE = os.getenv("MODELS_CANARY_FILE","data/configs/models_canary.json")

def pick_version(task: str) -> str | None:
    try:
        with open(CANARY_FILE,"r",encoding="utf-8") as fh:
            cfg = json.load(fh)
        task_cfg = cfg.get("tasks",{}).get(task, {})
        weights = task_cfg.get("weights", {})
        if not weights:
            return task_cfg.get("default")
        # Weighted choice
        items = list(weights.items())
        versions = [k for k,_ in items]
        probs = [max(0,float(w)) for _,w in items]
        total = sum(probs) or 1.0
        probs = [p/total for p in probs]
        r = random.random()
        acc = 0.0
        for ver, p in zip(versions, probs):
            acc += p
            if r <= acc:
                return ver
        return task_cfg.get("default")
    except Exception:
        return None

@router.post("/ais/predict")
async def gateway_ais_predict(payload: dict, request: Request):
    # Choose model version if not provided
    task = payload.get("task") or os.getenv("AIS_MODEL_TASK","energy_forecast")
    payload = dict(payload)
    payload.setdefault("version", pick_version(task))
    async with httpx.AsyncClient() as client:
        r = await client.post(f"{AIS_URL}/predict", json=payload, timeout=30.0)
        return r.json()

@router.post("/forecast/energy")
async def gateway_forecast_energy(payload: dict, request: Request):
    payload = dict(payload)
    payload.setdefault("task","energy_forecast")
    payload.setdefault("version", pick_version("energy_forecast"))
    async with httpx.AsyncClient() as client:
        r = await client.post(f"{FORECAST_URL}/energy", json=payload, timeout=30.0)
        return r.json()

@router.post("/forecast/eta")
async def gateway_forecast_eta(payload: dict, request: Request):
    payload = dict(payload)
    payload.setdefault("task","eta_forecast")
    payload.setdefault("version", pick_version("eta_forecast"))
    async with httpx.AsyncClient() as client:
        r = await client.post(f"{FORECAST_URL}/eta", json=payload, timeout=30.0)
        return r.json()
