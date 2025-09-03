from libs.runtime.service_entry import run as _svc_run
from services.observability.selfcheck import snapshot as _self_snapshot
import threading, time, os
from typing import Dict
from libs.logging.logger import get_logger
from libs.logging.metrics import Gauge, Counter, instrument_fastapi, metrics_app
from libs.observability.bootstrap import init as _nereus_obs_init
from libs.security.internal import install_internal_auth
install_internal_auth(app, exempt_paths=['/status', '/status*', '/docs*', '/openapi.json'])

_nereus_obs_init('apps.healthd')


logger = get_logger("healthd")

TEMP = Gauge("healthd_temp_c","Internal temperature (°C)")
HUM = Gauge("healthd_humidity_pct","Relative humidity (%)")
VIB = Gauge("healthd_vibration_g","Vibration (g)")
OK = Gauge("healthd_ok","Health OK (1/0)")
ALARM = Counter("healthd_alarm_total","Health alarms",["kind"])

_state: Dict[str, float] = {"temp_c": 25.0, "humidity_pct": 40.0, "vibration_g": 0.1, "ok": 1}

def http_server(cfg):
    try:
        from fastapi import FastAPI
        app = FastAPI()
        app.mount("/metrics", metrics_app())
        instrument_fastapi(app, "healthd")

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
    from apps.healthd.policy import load_config
    from apps.healthd.state_store import save_state, load_state, append_journal
    cfg = load_config()
    snap = load_state()
    _state.update(snap or {})
    logger.info(f"healthd start; snap={snap} cfg={cfg}")

    if cfg["http"]["enabled"]:
        t = threading.Thread(target=http_server, args=(cfg,), daemon=True)
        t.start()

    lim = cfg["limits"]

    while True:
        # Lectura "real": por env/archivo (drivers se pueden agregar)
        temp = float(os.getenv("TEMP_C","25.0"))
        hum  = float(os.getenv("HUMIDITY_PCT","40.0"))
        vib  = float(os.getenv("VIBRATION_G","0.1"))

        ok = 1
        if temp > float(lim["temp_c_max"]): ok=0; ALARM.labels("temp").inc()
        if hum  > float(lim["humidity_pct_max"]): ok=0; ALARM.labels("humidity").inc()
        if vib  > float(lim["vibration_g_max"]): ok=0; ALARM.labels("vibration").inc()

        _state.update({"temp_c":temp, "humidity_pct":hum, "vibration_g":vib, "ok": ok})

        try:
            TEMP.set(temp); HUM.set(hum); VIB.set(vib); OK.set(ok)
        except Exception: pass

        save_state(_state)
        append_journal({"type":"status","payload":_state})
        time.sleep(float(cfg["report"]["interval_sec"]))

if __name__ == "__main__":
    _svc_run(_svc_run)
# --- Healthd: fault tree + self-test programado ---
import asyncio
from libs.health.fta import FaultTree, periodic_selftest

ft = FaultTree()
selftest_ok = True

async def _run_selftest():
    # simple check; reemplazable por pruebas reales de HW
    return True

async def _on_result(ok: bool):
    global selftest_ok
    selftest_ok = ok

@app.on_event("startup")
async def _startup_bg():
    asyncio.create_task(periodic_selftest(_run_selftest, 3600, _on_result))

@app.post("/health/fta")
def analyze_fta(symptoms: list[str]):
    return {"suspects": ft.analyze(symptoms)}

@app.get("/health/selftest_status")
def selftest_status():
    return {"ok": bool(selftest_ok)}


CHECKS = [{"name":"sensors_ok","severity":"high","ok":True},
          {"name":"energy_margin","severity":"high","ok":True},
          {"name":"comms_links","severity":"medium","ok":True}]

@app.get("/health/matrix")
def health_matrix():
    return {"checks": CHECKS}