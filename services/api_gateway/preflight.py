from fastapi import APIRouter, Body
from libs.safety.rules import enforce_all, Enclavamientos, SafetyViolation
from libs.energy.forecast_bridge import plan_with_forecast

router = APIRouter()

@router.post("/preflight")
def preflight(body: dict = Body(...)):
    reasons = {}
    # Safety checks
    encl = Enclavamientos(
        hatch_closed=bool(body.get("hatch_closed", True)),
        seals_ok=bool(body.get("seals_ok", True)),
        battery_locked=bool(body.get("battery_locked", True)),
    )
    payload_kg = float(body.get("payload_kg", 0.0))
    target_depth_m = float(body.get("target_depth_m", 0.0))
    try:
        enforce_all(payload_kg, target_depth_m, encl)
        safety_ok = True
    except SafetyViolation as e:
        safety_ok = False
        reasons["safety"] = str(e)

    # Energy projection (24h)
    panel_watts = float(body.get("panel_watts", 50.0))
    n_panels = int(body.get("n_panels", 6))
    eff = float(body.get("eff", 1.0))
    load_w = float(body.get("load_w", 400.0))
    batt_wh = float(body.get("batt_wh", 15000.0))
    soc_now = float(body.get("soc_now", 80.0))

    wh_day, soc_24h = plan_with_forecast(panel_watts, n_panels, eff, load_w, batt_wh, soc_now)
    energy_ok = soc_24h >= 15.0
    if not energy_ok:
        reasons["energy"] = "soc_24h_below_floor"

    ok = safety_ok and energy_ok
    return {"ok": ok, "reasons": reasons, "projected": {"wh_day": wh_day, "soc_24h": soc_24h}}
