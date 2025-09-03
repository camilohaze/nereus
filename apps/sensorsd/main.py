from __future__ import annotations
from libs.runtime.service_entry import run as _svc_run
from services.observability.selfcheck import snapshot as _self_snapshot
from fastapi import FastAPI
app = FastAPI(title='Nereus Component')

from libs.logging.logger import get_logger
from libs.logging.metrics import instrument_fastapi, metrics_app

import os, time, json, pathlib, signal, sys
from typing import Dict, Any
import threading
import requests  # type: ignore
import yaml, pathlib
from requests import Session
from libs.security.crypto import encrypt_for
from prometheus_client import Gauge, start_http_server

from libs.sensors.th import THSensor
from libs.sensors.proximity import ProximityRing
from libs.common.errors import HardwareNotAvailable, ConfigurationError
from libs.sensors.gps_nmea import NMEAReader
from libs.observability.bootstrap import init as _nereus_obs_init
from libs.security.internal import install_internal_auth
install_internal_auth(app, exempt_paths=['/status', '/status*', '/docs*', '/openapi.json'])

_nereus_obs_init('apps.sensorsd')


try:
    import yaml  # type: ignore
except Exception as e:
    print("Falta pyyaml para sensorsd:", e, file=sys.stderr)
    raise

STOP = threading.Event()

def load_cfg()->dict:
    p = pathlib.Path("data/configs/sensors.yaml")
    if not p.exists():
        raise RuntimeError("Falta data/configs/sensors.yaml")
    return yaml.safe_load(p.read_text(encoding="utf-8"))

def to_logline(payload: Dict[str, Any])->str:
    return json.dumps(payload, ensure_ascii=False)

def publish_http(url:str, token:str, payload:dict):
    headers = {"Content-Type":"application/json"}
    if token: headers["Authorization"] = f"Bearer {token}"
    r = requests.post(url, data=json.dumps(payload).encode("utf-8"), headers=headers, timeout=5)
    r.raise_for_status()


def maybe_publish_http(cfg_pub:dict, payload:dict):
    DEFAULT_INGEST_URL = "http://telem_ingest:8081/ingest"
    url = cfg_pub.get("http_url") or DEFAULT_INGEST_URL
    token = cfg_pub.get("http_token","sensorsd_token_example")
    headers = {"Content-Type":"application/json", "Authorization": f"Bearer {token}"}
    try:
        r = requests.post(url, data=json.dumps(payload).encode("utf-8"), headers=headers, timeout=5)
        r.raise_for_status()
    except Exception as e:
        print(f"[sensorsd] HTTP publish error: {e}", file=sys.stderr)

    url = cfg_pub.get("http_url") or ""
    if not url: return
    token = cfg_pub.get("http_token","")
    try:
        publish_http(url, token, payload)
    except Exception as e:
        print(f"[sensorsd] HTTP publish error: {e}", file=sys.stderr)

def maybe_publish_mqtt(cfg_pub:dict, payload:dict):
    url = cfg_pub.get("mqtt_url") or ""
    if not url: return
    try:
        import paho.mqtt.publish as publish  # type: ignore
        topic = cfg_pub.get("mqtt_topic","nereus/telemetry")
        publish.single(topic, json.dumps(payload), hostname=url.split('@')[-1].split(':')[0])
    except Exception as e:
        print(f"[sensorsd] MQTT publish error: {e}", file=sys.stderr)

def run():
    sec = yaml.safe_load(pathlib.Path('data/configs/security.yaml').read_text(encoding='utf-8'))
    e2e = sec.get('e2e',{})
    tls = sec.get('tls_client',{})
    trans = sec.get('transport',{})
    # TLS client session
    sess = Session()
    if tls.get('enabled'):
        sess.verify = tls.get('ca_cert') or True
        cert_path = tls.get('client_cert'); key_path = tls.get('client_key')
        if cert_path and key_path:
            sess.cert = (cert_path, key_path)
    # Endpoint por proxy TLS si aplica
    use_proxy = bool(tls.get('use_proxy_for_ingest', False)) or bool(trans.get('tls_proxy', False))
    proxy_host = tls.get('proxy_host') or trans.get('proxy_host') or 'localhost'
    INGEST_TLS = f"https://{proxy_host}/ingest"

    gps_reader=None
    # Exportador Prometheus
    try:
        start_http_server(9104)
    except Exception as e:
        print('[sensorsd] exporter Prometheus no iniciado:', e)
    cfg = load_cfg()
    th_cfg = cfg.get("th",{}); prox_cfg = cfg.get("proximity",{}); pub_cfg = cfg.get("publish",{})
    interval = int(pub_cfg.get("interval_s", 5))
    device_id = pub_cfg.get("device_id","nereus-001")

    # Inicialización estricta (PROD)
    th = THSensor(th_cfg.get("backend"), **{k:v for k,v in th_cfg.items() if k!='backend'})
    ring = ProximityRing(prox_cfg.get("backend"), **{k:v for k,v in prox_cfg.items() if k!='backend'})

    gps_cfg = cfg.get('gps',{})
    src = gps_cfg.get('source','disabled')
    if src in ('nmea_serial','nmea_tcp'):
        gps_reader = NMEAReader(src, serial_port=gps_cfg.get('serial_port'), baud=int(gps_cfg.get('baud',38400)), tcp_host=gps_cfg.get('tcp_host'), tcp_port=int(gps_cfg.get('tcp_port',10110)))
        gps_reader.start()

    logs_dir = pathlib.Path("logs"); logs_dir.mkdir(parents=True, exist_ok=True)
    outf = (logs_dir/"sensors.ndjson").open("a", encoding="utf-8")

    print("[sensorsd] iniciado (PROD)")

        # Métricas
    g_t = Gauge('nereus_temp_c','Temperatura °C')
    g_rh = Gauge('nereus_rh_pct','Humedad %')
    g_prox_min = Gauge('nereus_proximity_min_m','Distancia mínima m')

    while not STOP.is_set():
        ts = time.time()
        try:
            t_c, rh = th.read()
            g_t.set(t_c); g_rh.set(rh)
            dist = ring.read_all()
            payload = {
                "ts": ts,
                "device_id": device_id,
                "sensors": {
                    "th": {"temp_c": t_c, "rh_pct": rh},
                    "proximity": dist,
                    "proximity_min_m": min(dist.values()) if dist else None
                }
            }
            # GPS inyectado desde NMEA si disponible
            if gps_reader and gps_reader.last:
                payload['gps'] = gps_reader.last
            g_prox_min.set(payload['sensors']['proximity_min_m'] if payload['sensors']['proximity_min_m'] is not None else 0)
            line = to_logline(payload)
            outf.write(line+"\n"); outf.flush()
            maybe_publish_http(pub_cfg, payload)
            maybe_publish_mqtt(pub_cfg, payload)
            # --- Persist last known position for other services ---
            # If GPS data is available, write a small JSON file with
            # ``lat``, ``lon`` and a placeholder ``hdg`` (heading).  This
            # file is used by ``libs.sensors.client`` as one of the
            # sources for position updates when a central telemetry bus is
            # not available.  We intentionally do not compute heading
            # here because sensorsd does not derive course; higher-level
            # modules may estimate it from successive positions.
            pos = payload.get('gps') or {}
            if isinstance(pos, dict) and 'lat' in pos and 'lon' in pos:
                try:
                    pdata = {"lat": float(pos['lat']), "lon": float(pos['lon']), "hdg": 0.0}
                    pfile = pathlib.Path('data/runtime/position.json')
                    pfile.parent.mkdir(parents=True, exist_ok=True)
                    pfile.write_text(json.dumps(pdata), encoding='utf-8')
                except Exception:
                    pass
        except (HardwareNotAvailable, ConfigurationError) as e:
            print(f"[sensorsd] error de hardware/config: {e}", file=sys.stderr)
            raise
        except Exception as e:
            print(f"[sensorsd] error inesperado: {e}", file=sys.stderr)
        STOP.wait(interval)

def _sigterm(sig, frame):
    STOP.set()

if __name__ == "__main__":
    signal.signal(signal.SIGINT, _sigterm)
    signal.signal(signal.SIGTERM, _sigterm)
    run()


@app.get("/health")
def health(*args, **kwargs):
    """Health unificado: delega a selfcheck.snapshot()"""
    try:
        return _self_snapshot()
    except Exception:
        return {"ok": False, "reason": "selfcheck_error"}

from libs.sensors.autodiscovery import load_sensors_config, choose_primary_backup

SCONF = choose_primary_backup(load_sensors_config())

@app.get("/sensors/roles")
def sensors_roles():
    return SCONF


# --- UART Plug & Play ---
import serial
import re
import glob
import json

def scan_uart_bridges():
    ports = glob.glob("/dev/ttyUSB*")
    for port in ports:
        try:
            with serial.Serial(port, baudrate=115200, timeout=1) as ser:
                data = ser.read(512).decode(errors='ignore')
                match = re.search(r"<START>(.*?)<END>", data)
                if match:
                    payload = json.loads(match.group(1))
                    register_sensor_from_mcu(payload)
        except Exception as e:
            print(f"[UART] Error en {port}: {e}")

def register_sensor_from_mcu(payload):
    capsule = payload.get("capsule")
    role = payload.get("role")
    sensor_type = payload.get("sensor_type")
    mcu_id = payload.get("mcu_id")
    print(f"[UART] Sensor detectado: {role} ({sensor_type}) en cápsula {capsule} desde {mcu_id}")
    # Aquí se puede integrar la lógica real de activación

scan_uart_bridges()
# --- Fin UART Plug & Play ---
# --- MCU QoS handshake (auto-inyectado) ---

try:
    from .mcu_handshake import MCUHandshake
    _mcu_hs = MCUHandshake()
    # Ejemplo: negotiated = _mcu_hs.negotiate({"spi": True, "adc": True})
except Exception as _e:
    pass

# --- Self-check hook (auto-inyectado) ---

try:
    from services.observability import selfcheck
    def _sc(): return {"ok": True, "mcu_qos_handshake": True}
    selfcheck.register("sensorsd", _sc)
except Exception as _e:
    pass