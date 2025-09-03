from __future__ import annotations


import time, json, pathlib, requests

RUNTIME = pathlib.Path("data/runtime"); RUNTIME.mkdir(parents=True, exist_ok=True)
STATE_P = RUNTIME/"loiter_midday_state.json"
HINT_P  = RUNTIME/"planner_hint.json"
SOLAR_P = RUNTIME/"solar_window.json"

API = "http://api_gateway:8000"

def _same_day(ts1: float, ts2: float)->bool:
    import datetime as dt
    d1 = dt.datetime.utcfromtimestamp(ts1).date()
    d2 = dt.datetime.utcfromtimestamp(ts2).date()
    return d1==d2

def run():
    print("[loiter_middayd] iniciado")
    st = {"last_loiter_ts": 0.0}
    if STATE_P.exists():
        try: st = json.loads(STATE_P.read_text(encoding="utf-8"))
        except: pass
    while True:
        try:
            if HINT_P.exists() and SOLAR_P.exists():
                hint = json.loads(HINT_P.read_text(encoding="utf-8"))
                solar = json.loads(SOLAR_P.read_text(encoding="utf-8"))
                rec = (hint.get("recommendation") or "").lower()
                noon_iso = solar.get("solar_noon")
                # aceptar ventana ±20 min alrededor del mediodía local
                import dateutil.parser, datetime as dt, pytz
                tz = pytz.timezone(solar.get("tz","UTC"))
                noon = dateutil.parser.isoparse(noon_iso).astimezone(tz)
                now = dt.datetime.now(tz)
                if abs((now-noon).total_seconds()) <= 20*60:
                    if rec=="loiter_midday":
                        # no repetir en el mismo día
                        if not _same_day(now.timestamp(), st.get("last_loiter_ts",0.0)):
                            try:
                                r = requests.post(API+"/nav/loiter", json={"radius_m": 25.0, "duration_s": 1200.0}, timeout=3)
                                if r.ok:
                                    st["last_loiter_ts"]= now.timestamp()
                                    STATE_P.write_text(json.dumps(st, ensure_ascii=False, indent=2), encoding="utf-8")
                            except Exception:
                                pass
        except Exception:
            pass
        time.sleep(10)

if __name__ == "__main__":
    run()
