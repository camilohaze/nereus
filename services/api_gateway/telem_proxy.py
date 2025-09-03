
from fastapi import APIRouter, HTTPException, Query
import requests, pathlib, yaml

CFG = yaml.safe_load(pathlib.Path("data/configs/api_gateway.yaml").read_text(encoding="utf-8"))
TELEM_URL = CFG["telem_ingest"]["url"].rstrip("/")
TELEM_TOKEN = CFG["telem_ingest"]["token"]

router = APIRouter(prefix="/telem", tags=["telemetry"])

@router.get("/query")
def query(device_id: str|None = Query(default=None), limit: int = Query(default=100, ge=1, le=1000)):
    try:
        headers = {"Authorization": f"Bearer {TELEM_TOKEN}"}
        r = requests.get(f"{TELEM_URL}/query", params={"device_id":device_id, "limit":limit}, headers=headers, timeout=5)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"telem_ingest: {e}")
