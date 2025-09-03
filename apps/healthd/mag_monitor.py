from __future__ import annotations


import time, json, pathlib, requests, os

STATE_FILE = pathlib.Path('data/runtime/mag_quality_state.json')
OVERRIDE_FILE = pathlib.Path('data/runtime/heading_override.json')
ALERTS_FILE = pathlib.Path('docs/OPS/reports/health/alerts.json')

AUD_URL = os.environ.get('REPORT_SERVICE_PROXY', 'http://api_gateway:8000/audit/append')
API_QL = os.environ.get('MAG_QUALITY_URL', 'http://api_gateway:8000/sensors/mag/calibration/quality_live')

def _audit(ev: dict):
    try: requests.post(AUD_URL, json=ev, timeout=2)
    except Exception: pass

def _write_override(mag_enabled: bool):
    OVERRIDE_FILE.parent.mkdir(parents=True, exist_ok=True)
    OVERRIDE_FILE.write_text(json.dumps({'mag_enabled': mag_enabled, 'ts': time.time()}), encoding='utf-8')

def _load_alerts()->list:
    if ALERTS_FILE.exists():
        try: return json.loads(ALERTS_FILE.read_text(encoding='utf-8'))
        except Exception: return []
    return []

def _save_alerts(arr: list):
    ALERTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    ALERTS_FILE.write_text(json.dumps(arr, ensure_ascii=False, indent=2), encoding='utf-8')

def _set_alert(active: bool, payload: dict):
    alerts = _load_alerts()
    # simple: mantener una por clave 'key'
    key = payload.get('key', 'mag_quality')
    alerts = [a for a in alerts if a.get('key') != key]
    if active:
        alerts.append(payload)
    _save_alerts(alerts)

def loop(interval_sec: float = 2.0):
    last_state=None
    while True:
        try:
            r = requests.get(API_QL, timeout=2)
            if r.ok:
                j = r.json()
                sid = j.get('sid')
                q   = j.get('quality')
                q_up, q_down = j.get('q_up', 0.65), j.get('q_down', 0.55)
                # leer estado desde archivo (lo mantiene sensors_mag_api)
                if STATE_FILE.exists():
                    try: prev = json.loads(STATE_FILE.read_text(encoding='utf-8'))
                    except Exception: prev = {}
                else:
                    prev = {}
                state = prev.get('state')  # 'above'/'below'/None
                # decidir mag_enabled y alerta
                if state == 'below':
                    _write_override(False)
                    _set_alert(True, {
                        'key': 'mag_quality',
                        'type': 'warning',
                        'title': 'Magnetómetro con baja calidad',
                        'details': {'quality': q, 'q_down': q_down, 'sid': sid},
                        'ts': time.time()
                    })
                elif state == 'above':
                    _write_override(True)
                    _set_alert(False, {'key': 'mag_quality'})
                # auditar cambios de estado (si cambió)
                if state != last_state and state in ('above','below'):
                    _audit({'type': 'mag_quality_state', 'state': state, 'q': q, 'sid': sid})
                    last_state = state
        except Exception:
            pass
        time.sleep(interval_sec)

if __name__ == '__main__':
    loop()
