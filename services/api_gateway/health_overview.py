
from fastapi import APIRouter
import pathlib, json

router = APIRouter(prefix="/health", tags=["health"])

def read_json(p: pathlib.Path):
    try:
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        pass
    return None

@router.get("/overview")
def overview():
    assets = read_json(pathlib.Path("docs/OPS/reports/assets_check.json"))
    smoke  = read_json(pathlib.Path("docs/OPS/reports/smoke_latest.json"))
    rollup = read_json(pathlib.Path("docs/OPS/reports/rollup/weekly_summary.json"))
    dtn    = read_json(pathlib.Path("data/runtime/dtn_status.json"))
    outbox_count = len(list(pathlib.Path("data/runtime/reports/outbox").glob("*.json"))) if pathlib.Path("data/runtime/reports/outbox").exists() else 0
    return {
        "assets": assets,
        "smoke": smoke,
        "rollup": rollup,
        "dtn": dtn or {"status":"unknown"},
        "outbox_count": outbox_count
    }
