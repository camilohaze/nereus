from libs.runtime.service_entry import run as _svc_run
from services.observability.selfcheck import snapshot as _self_snapshot
import threading, time, os
from typing import Dict
from libs.logging.logger import get_logger
from libs.logging.metrics import Gauge, Counter, instrument_fastapi, metrics_app
from apps.energyd.policy import load_config
from apps.energyd.state_store import save_state, load_state, append_journal
from libs.observability.bootstrap import init as _nereus_obs_init
from libs.security.internal import install_internal_auth
install_internal_auth(app, exempt_paths=['/status', '/status*', '/docs*', '/openapi.json'])

_nereus_obs_init('apps.energyd')


logger = get_logger("energyd")

# Métricas
SOC = Gauge("energyd_soc_pct","State of charge (%)")
PWR_IN = Gauge("energyd_power_in_w","PV input power (W)")
PWR_OUT = Gauge("energyd_power_out_w","Load/bus power (W)")
PV_PANELS = Gauge("energyd_pv_panels_active","Active PV panels")
VIOL = Counter("energyd_reserve_violations_total","Times reserve SOC violated")

_state: Dict[str, float] = {"soc_pct": 50.0, "power_in_w": 0.0, "power_out_w": 0.0, "pv_on": 0}

def http_server(cfg):
    try:
        from fastapi import FastAPI
        app = FastAPI()
        app.mount("/metrics", metrics_app())
        instrument_fastapi(app, "energyd")

        @app.get("/health")
        def health(*args, **kwargs):
            """Health unificado: delega a selfcheck.snapshot()"""
            try:
                return _self_snapshot()
            except Exception:
                return {"ok": False, "reason": "selfcheck_error"}


        @app.get("/status")
        def status():
            return _state

        import uvicorn
        uvicorn.run(app, host=cfg["http"]["host"], port=int(cfg["http"]["port"]), log_level="warning")
    except Exception as e:
        logger.error(f"http_server error: {e}")

def main():
    cfg = load_config()
    snap = load_state()
    _state.update(snap or {})
    logger.info(f"energyd start; snap={snap} cfg={cfg}")

    if cfg["http"]["enabled"]:
        t = threading.Thread(target=http_server, args=(cfg,), daemon=True)
        t.start()

    cap_wh = float(cfg["battery"]["capacity_wh"])
    reserve = float(cfg["battery"]["soc_reserve_pct"])

    while True:
        # Lectura de señales "reales" por archivo/env (listo para reemplazar por drivers)
        pv_count = int(os.getenv("PV_COUNT", str(cfg["mppt"]["count"])))
        pv_w = float(os.getenv("PV_W_TOTAL", "0"))  # total W medidos
        load_w = float(os.getenv("LOAD_W_TOTAL", "150"))  # consumo del sistema

        # Actualizamos estado (simple integración energética)
        dt_h = float(cfg["report"]["interval_sec"]) / 3600.0
        soc = _state.get("soc_pct", 50.0)
        net_w = pv_w - load_w
        delta_wh = net_w * dt_h
        soc = max(0.0, min(100.0, soc + (delta_wh / cap_wh) * 100.0))

        _state.update({
            "soc_pct": round(soc,3),
            "power_in_w": round(pv_w,2),
            "power_out_w": round(load_w,2),
            "pv_on": pv_count
        })

        # métricas
        try:
            SOC.set(_state["soc_pct"])
            PWR_IN.set(_state["power_in_w"])
            PWR_OUT.set(_state["power_out_w"])
            PV_PANELS.set(_state["pv_on"])
        except Exception:
            pass

        if _state["soc_pct"] < reserve:
            VIOL.inc()

        save_state(_state)
        append_journal({"type":"status","payload":_state})
        time.sleep(float(cfg["report"]["interval_sec"]))

if __name__ == "__main__":
    _svc_run(_svc_run)
# --- Energyd: autonomía y métricas p95/p99 ---
from libs.energy.autonomy import predict_runtime_minutes
import time, statistics

_lat_samples = []

@app.post("/energy/predict")
def predict(payload: dict):
    t0 = time.perf_counter()
    minutes = predict_runtime_minutes(payload.get("pin", []), payload.get("pout", []), payload.get("soc_wh", 0))
    _lat_samples.append((time.perf_counter()-t0)*1000.0)
    return {"minutes": minutes}

@app.get("/energy/latency_stats")
def latency_stats():
    samples = [x for x in _lat_samples[-200:]]
    if not samples:
        return {"p95": 0, "p99": 0, "n": 0}
    samples.sort()
    def perc(p): 
        k = int(len(samples)*p/100.0)-1
        k = max(0, min(len(samples)-1, k))
        return samples[k]
    return {"p95": perc(95), "p99": perc(99), "n": len(samples)}


@app.post("/energy/what_if")
def energy_what_if(ctx: dict):
    # ctx: {"distance_nm": float, "avg_speed_kn": float, "payload_kg": float}
    d = float(ctx.get("distance_nm", 10.0))
    v = max(0.1, float(ctx.get("avg_speed_kn", 2.0)))
    p = float(ctx.get("payload_kg", 10.0))
    wh_km = 120.0 + 0.5*p  # toy model
    wh_total = wh_km * (d*1.852)
    return {"wh_total": round(wh_total,2), "ete_h": round((d/max(0.1,v)),2)}

from pydantic import BaseModel
class IVScheduleIn(BaseModel):
    when: str = "now"
    duration_s: int = 30

@app.post("/iv/schedule")
def schedule_iv_sweep(payload: IVScheduleIn):
    # schedule immediate or timed IV sweep
    return {"ok": True, "iv_sweep": {"when": payload.when, "duration_s": payload.duration_s}}
# --- EAMO hook (auto-inyectado) ---

try:
    from .energy_policy import EnergyPolicyManager
    import threading
    def _read_ctx(key:str):
        return globals().get("STATE", {}).get(key, 50.0 if key=="battery_pct" else False)
    def _publish_ctx(topic:str, payload:dict):
        globals().setdefault("BUS_OUT", []).append((topic, payload))
    _eam = EnergyPolicyManager()
    threading.Thread(target=_eam.run_daemon, args=(_read_ctx,_publish_ctx,10), daemon=True).start()
except Exception as _e:
    pass