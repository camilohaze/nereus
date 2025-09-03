from __future__ import annotations


import time, json, pathlib, requests, os
from libs.navigation.control.gains import resolve_profile

OUT = pathlib.Path("data/runtime/gains_effective.json")
STATS = pathlib.Path("data/runtime/mission_profile_stats.json")
MISSION_STATE = pathlib.Path("data/runtime/mission_state.json")
AUD_URL = os.environ.get('REPORT_SERVICE_PROXY', 'http://api_gateway:8000/audit/append')

def _audit(ev: dict):
    try: requests.post(AUD_URL, json=ev, timeout=2)
    except Exception: pass

def _mission_id():
    if MISSION_STATE.exists():
        try:
            j = json.loads(MISSION_STATE.read_text(encoding='utf-8'))
            return j.get('mission_id') or j.get('id') or 'default'
        except Exception:
            return 'default'
    return 'default'

def _bump_stats(prev_prof: str, new_prof: str, reason: str):
    STATS.parent.mkdir(parents=True, exist_ok=True)
    js = {}
    if STATS.exists():
        try: js = json.loads(STATS.read_text(encoding='utf-8'))
        except Exception: js = {}
    mid = _mission_id()
    d = js.get(mid) or {"total_changes":0, "by_transition":{}, "last_change_ts":0}
    d["total_changes"] = int(d.get("total_changes",0)) + 1
    key = f"{prev_prof}->{new_prof}"
    d["by_transition"][key] = int(d["by_transition"].get(key,0)) + 1
    d["last_change_ts"] = time.time()
    js[mid] = d
    STATS.write_text(json.dumps(js, indent=2), encoding='utf-8')


def loop(interval_sec: float = 1.5):
    last = None
    last_profile = None
    while True:
        eff, g, reason = resolve_profile()
        obj = {"profile": eff, "yaw_kp": g.yaw_kp, "yaw_ki": g.yaw_ki, "yaw_kd": g.yaw_kd, "cog_weight": g.cog_weight, "gyro_weight": g.gyro_weight, "yaw_rate_limit_dps": g.yaw_rate_limit_dps, "heading_step_limit_deg": g.heading_step_limit_deg, "reason": reason, "ts": time.time()}
        s = json.dumps(obj, sort_keys=True)
        if s != last:
            OUT.parent.mkdir(parents=True, exist_ok=True)
            OUT.write_text(json.dumps(obj, indent=2), encoding='utf-8')
            _audit({"type":"nav_profile_effective", "profile": eff, "reason": reason, "g": obj})
            if last_profile is not None and last_profile != eff:
                _bump_stats(last_profile, eff, reason)
            last_profile = eff
            last = s
        time.sleep(interval_sec)

if __name__ == '__main__':
    loop()
