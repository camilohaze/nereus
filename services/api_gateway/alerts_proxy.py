
from fastapi import APIRouter, Body, HTTPException
import requests, yaml, pathlib

CFG = yaml.safe_load(pathlib.Path("data/configs/api_gateway.yaml").read_text(encoding="utf-8"))
AL_URL = CFG["alerts"]["url"].rstrip("/")
AL_TOKEN = CFG["alerts"].get("token","")

router = APIRouter(prefix="/alerts", tags=["alerts"])

@router.post("/eval")
def eval_alerts(body: dict = Body(...)):
    try:
        headers = {"Content-Type":"application/json"}
        if AL_TOKEN: headers["Authorization"] = f"Bearer {AL_TOKEN}"
        r = requests.post(f"{AL_URL}/eval", json=body, headers=headers, timeout=5)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"alerts: {e}")
