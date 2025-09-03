
from fastapi import APIRouter
import pathlib, json, time

router = APIRouter(prefix="/health", tags=["health-alerts"])
ALERTS_FILE = pathlib.Path('docs/OPS/reports/health/alerts.json')

@router.get("/alerts")
def alerts():
    if not ALERTS_FILE.exists(): return {"items": []}
    try:
        arr = json.loads(ALERTS_FILE.read_text(encoding='utf-8'))
        # ordenar por ts desc
        arr.sort(key=lambda x: x.get('ts', 0), reverse=True)
        return {"items": arr}
    except Exception:
        return {"items": []}
