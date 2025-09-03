from fastapi import APIRouter, Query
from pathlib import Path
import json
from libs.energy.forecast_bridge import plan_with_forecast

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

RUNTIME = Path("data/runtime")
ALERTS_DIR = Path("data/alerts")

def _load_json(p: Path):
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None

@router.get("/summary")
def summary(panel_watts: float = 50.0, n_panels: int = 6, eff: float = 1.0, load_w: float = 400.0, batt_wh: float = 15000.0, soc_now: float = 80.0):
    state = _load_json(RUNTIME / "controller_state.json")
    wh_day, soc_24h = plan_with_forecast(panel_watts, n_panels, eff, load_w, batt_wh, soc_now)
    geofence = _load_json(Path("data/configs/geofences.json"))
    return {
        "controller": state,
        "energy": {"wh_day": wh_day, "soc_24h": soc_24h},
        "geofence": {"active": geofence is not None}
    }
