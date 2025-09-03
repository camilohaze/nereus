from libs.runtime.service_entry import run as _svc_run
from services.observability.selfcheck import snapshot as _self_snapshot
from libs.logging.logger import get_logger
from libs.logging.metrics import instrument_fastapi, metrics_app

from fastapi import FastAPI, Body, Response
from typing import Dict, Any
import time, os, requests

from libs.ris.prioritizer import score as ris_score
from libs.observability.bootstrap import init as _nereus_obs_init
from libs.security.internal import install_internal_auth
install_internal_auth(app, exempt_paths=['/status', '/status*', '/docs*', '/openapi.json'])

_nereus_obs_init('services.alerts')


app = FastAPI(title="Nereus Alerts")

# Umbrales base (ajustables por env)
T_MAX = float(os.environ.get("ALERT_T_MAX","60.0"))
RH_MAX = float(os.environ.get("ALERT_RH_MAX","95.0"))
PROX_MIN = float(os.environ.get("ALERT_PROX_MIN","0.8"))   # m

def _eval(frame: Dict[str,Any])->Dict[str,Any]:
    ts = frame.get("ts", time.time())
    dev = frame.get("device_id","")
    sensors = frame.get("sensors",{})
    alerts=[]

    th = sensors.get("th",{})
    if th:
        t = float(th.get("temp_c", -273)); rh = float(th.get("rh_pct", -1))
        if t > T_MAX: alerts.append({"kind":"overtemp","value":t,"limit":T_MAX})
        if rh > RH_MAX: alerts.append({"kind":"overhumid","value":rh,"limit":RH_MAX})

    prox = sensors.get("proximity",{})
    if prox:
        m = min(prox.values()) if prox else 999.0
        if m < PROX_MIN: alerts.append({"kind":"proximity_low","value":m,"limit":PROX_MIN})

    # Scoring RIS: mayor con criticidad, energía baja o proximidad alta (simples flags)
    pkt = {"kind":"alarm" if alerts else "info",
           "risk": 1.0 if alerts else 0.1,
           "energy_low": bool(frame.get("energy_low", False)),
           "proximity": max(0.0, 1.0 - float(sensors.get("proximity_min_m", 1.0))),
           "size": 512}
    priority = ris_score(pkt)
    [ALERT_CNT.labels(a.get('kind','unknown')).inc() for a in alerts]
    return {"ts": ts, "device_id": dev, "alerts": alerts, "priority": priority}

@app.post("/eval")
def eval_alerts(body: Dict[str,Any] = Body(...)):
    return _eval(body)


from prometheus_client import Counter, CONTENT_TYPE_LATEST, generate_latest
ALERT_CNT = Counter("nereus_alerts_total", "Alertas generadas", ["kind"])

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


import yaml, pathlib
CFG = yaml.safe_load(pathlib.Path("data/configs/alerts.yaml").read_text(encoding="utf-8"))

def _push_dtn(payload: dict):
    try:
        url = CFG.get("dtn_url","").strip()
        if not url: return
        token = CFG.get("token","").strip()
        headers = {"Content-Type":"application/json"}
        if token: headers["Authorization"] = f"Bearer {token}"
        requests.post(url, json=payload, headers=headers, timeout=5)
    except Exception:
        pass

@app.post("/eval_and_send")
def eval_and_send(body: Dict[str,Any] = Body(...)):
    res = _eval(body)
    thr = float(CFG.get("priority_threshold",0.7))
    if res.get("priority",0) >= thr:
        _push_dtn({"priority": res["priority"], "alerts": res["alerts"], "device_id": res.get("device_id",""), "ts": res.get("ts")})
    return res


@app.get("/health")
def health(*args, **kwargs):
    """Health unificado: delega a selfcheck.snapshot()"""
    try:
        return _self_snapshot()
    except Exception:
        return {"ok": False, "reason": "selfcheck_error"}

from pathlib import Path

RULES = Path("data/configs/alerts.yml")
if not RULES.exists():
    RULES.write_text("rules:\n  - if: 'battery<20'\n    severity: high\n", encoding="utf-8")

@app.post("/alerts/eval")
def alerts_eval(ctx: dict):
    rules = yaml.safe_load(RULES.read_text(encoding="utf-8")) or {}
    fired = []
    battery = float(ctx.get("battery", 100))
    for r in rules.get("rules", []):
        if r.get("if") == "battery<20" and battery < 20:
            fired.append({"severity": r.get("severity","low"), "rule": r.get("if")})
    return {"alerts": fired}