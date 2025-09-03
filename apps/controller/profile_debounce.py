from __future__ import annotations


import json, time, pathlib, yaml, requests, os

STATS = pathlib.Path('data/runtime/mission_profile_stats.json')
LOCK  = pathlib.Path('data/runtime/nav_profile_lock.json')
CFG   = pathlib.Path('data/configs/nav_profiles.yaml')
ALERTS= pathlib.Path('docs/OPS/reports/health/alerts.json')
AUD_URL = os.environ.get('REPORT_SERVICE_PROXY', 'http://api_gateway:8000/audit/append')

def _cfg():
    y = yaml.safe_load(CFG.read_text(encoding='utf-8')) if CFG.exists() else {}
    d = (y.get('debounce') or {})
    return int(d.get('max_changes_10min', 4)), int(d.get('lock_minutes', 15))

def _mission_id():
    p = pathlib.Path('data/runtime/mission_state.json')
    if p.exists():
        try: 
            j = json.loads(p.read_text(encoding='utf-8'))
            return j.get('mission_id') or j.get('id') or 'default'
        except Exception:
            pass
    return 'default'

def _audit(ev: dict):
    try: requests.post(AUD_URL, json=ev, timeout=2)
    except Exception: pass

def _alerts_load(): 
    if ALERTS.exists():
        try: return json.loads(ALERTS.read_text(encoding='utf-8'))
        except Exception: return []
    return []

def _alerts_save(arr:list):
    ALERTS.parent.mkdir(parents=True, exist_ok=True)
    ALERTS.write_text(json.dumps(arr, ensure_ascii=False, indent=2), encoding='utf-8')

def _set_advisory(active: bool, details: dict):
    arr = _alerts_load()
    key = 'nav_profile_flapping'
    arr = [a for a in arr if a.get('key') != key]
    if active:
        arr.append({
            'key': key,
            'type': 'advisory',
            'title': 'Perfil de control inestable (flapping)',
            'details': details,
            'ts': time.time()
        })
    _alerts_save(arr)

def _lock_set(minutes:int, reason:str, count:int):
    until = time.time() + 60*minutes
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    LOCK.write_text(json.dumps({'until_ts': until, 'reason': reason, 'count': count, 'ts': time.time()}), encoding='utf-8')
    _audit({'type':'nav_profile_lock','minutes': minutes, 'reason': reason, 'count': count, 'until_ts': until})

def _lock_clear():
    if LOCK.exists(): LOCK.unlink(missing_ok=True)
    _audit({'type':'nav_profile_unlock'})

def loop(interval_sec: float = 5.0):
    last_changes = None
    while True:
        try:
            mid = _mission_id()
            max10, mins = _cfg()
            # estimación de cambios en 10 min: aproximación por diferencia de contador total con ventana temporal
            # Simplificado: si total_changes crece en >max10 dentro de ~10 min, bloquea
            if STATS.exists():
                js = json.loads(STATS.read_text(encoding='utf-8'))
                d = js.get(mid) or {}
                total = int(d.get('total_changes', 0))
                ts_last = float(d.get('last_change_ts', 0))
                now = time.time()
                # Observador simple: cuando cambia total, registrar timestamp en runtime
                rt = pathlib.Path('data/runtime/_prof_obs.json')
                obs = json.loads(rt.read_text(encoding='utf-8')) if rt.exists() else {'events':[]}
                events = [ev for ev in obs.get('events',[]) if now-ev['ts'] <= 600]  # últimos 10 min
                if (not events) or (events and events[-1]['total'] != total):
                    events.append({'ts': now, 'total': total})
                obs['events'] = events
                rt.parent.mkdir(parents=True, exist_ok=True)
                rt.write_text(json.dumps(obs), encoding='utf-8')
                # Conteo en ventana
                if len(events) >= 2:
                    delta = events[-1]['total'] - events[0]['total']
                else:
                    delta = 0
                # Lock/unlock
                is_locked = False
                until_ts = 0
                if pathlib.Path('data/runtime/nav_profile_lock.json').exists():
                    try:
                        lk = json.loads(pathlib.Path('data/runtime/nav_profile_lock.json').read_text(encoding='utf-8'))
                        until_ts = float(lk.get('until_ts',0))
                        is_locked = now < until_ts
                    except Exception:
                        is_locked = False
                if (delta > max10) and (not is_locked):
                    _lock_set(mins, 'flapping', delta)
                    _set_advisory(True, {'delta_10min': delta, 'threshold': max10, 'lock_minutes': mins})
                elif is_locked and (now >= until_ts):
                    _lock_clear()
                    _set_advisory(False, {})
        except Exception:
            pass
        time.sleep(interval_sec)

if __name__ == '__main__':
    loop()
