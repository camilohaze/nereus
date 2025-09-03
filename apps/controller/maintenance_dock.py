from __future__ import annotations


import json, pathlib, time, requests, os

STATE = pathlib.Path('data/runtime/maintenance_dock.json')
AUD_URL = os.environ.get('REPORT_SERVICE_PROXY', 'http://api_gateway:8000/audit/append')

def enable(params: dict|None=None):
    obj = {'enabled': True, 'params': params or {'v':0.6, 'yaw_rate':0.05}, 'ts': time.time()}
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(obj, indent=2), encoding='utf-8')
    try: requests.post(AUD_URL, json={'type':'maintenance_dock','enabled':True,'params':obj['params']}, timeout=2)
    except Exception: pass
    return obj

def disable():
    STATE.unlink(missing_ok=True)
    try: requests.post(AUD_URL, json={'type':'maintenance_dock','enabled':False}, timeout=2)
    except Exception: pass
    return {'enabled': False}

def status():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding='utf-8'))
        except Exception: pass
    return {'enabled': False}
