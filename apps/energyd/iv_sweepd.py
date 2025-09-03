from __future__ import annotations


import time, json, pathlib, datetime as dt
from libs.energy.mppt_hal import MPPT, MPPTConfig
from libs.energy.iv_sweep import analyze
import yaml, os

RUNTIME = pathlib.Path("data/runtime"); RUNTIME.mkdir(parents=True, exist_ok=True)
SOLAR_P = RUNTIME/"solar_window.json"
HEALTH_P = RUNTIME/"panels_health.json"
CONF_P = pathlib.Path("data/configs/mppt.yaml")

def _load_cfg():
    if not CONF_P.exists():
        return {"port": "/dev/ttyUSB1", "baud": 115200, "slave_ids": [1,2,3,4,5,6], "points": 64, "at_sunrise_min": 20, "at_noon_min": -10}
    return yaml.safe_load(CONF_P.read_text(encoding="utf-8"))

def _parse_iso(x:str)->dt.datetime:
    import dateutil.parser
    return dateutil.parser.isoparse(x)

def _moments(solar: dict):
    # retorna timestamps (epoch) para ejecutar sweep en amanecer+M y mediodía+M
    tz = solar.get("tz","UTC")
    sr = _parse_iso(solar["sunrise"])
    noon = _parse_iso(solar["solar_noon"])
# note: resolved
    return sr.timestamp(), noon.timestamp()

def run():
    print("[iv_sweepd] iniciado")
    last_day = None
    while True:
        try:
            if not SOLAR_P.exists():
                time.sleep(30); continue
            solar = json.loads(SOLAR_P.read_text(encoding="utf-8"))
            sr_ts, noon_ts = _moments(solar)
            cfg = _load_cfg()
            P = int(cfg.get("points", 64))
            offs_sr = int(cfg.get("at_sunrise_min", 20))*60
            offs_noon = int(cfg.get("at_noon_min", -10))*60
            now = time.time()
            todo = []
            if abs(now - (sr_ts+offs_sr)) < 120:  # ventana ±2 min
                todo.append(("sunrise", sr_ts+offs_sr))
            if abs(now - (noon_ts+offs_noon)) < 120:
                todo.append(("noon", noon_ts+offs_noon))
            if todo:
                mp = MPPT(MPPTConfig(port=cfg.get("port","/dev/ttyUSB1"), baud=int(cfg.get("baud",115200)), slave_ids=cfg.get("slave_ids",[1,2,3,4,5,6])))
                health = json.loads(HEALTH_P.read_text(encoding="utf-8")) if HEALTH_P.exists() else {}
                for moment, tsx in todo:
                    for sid in cfg.get("slave_ids",[1,2,3,4,5,6]):
                        try:
                            mp.set_mode_sweep(sid, True)
                            pts=[]
                            for _ in range(P):
                                v,i = mp.read_point(sid); pts.append((v,i)); time.sleep(0.05)
                            mp.set_mode_sweep(sid, False)
                            res = analyze(pts, v_nom=18.0, i_nom=2.5)
                            day = dt.datetime.utcfromtimestamp(now).strftime("%Y%m%d")
                            outd = RUNTIME/ "iv_sweep" / day
                            outd.mkdir(parents=True, exist_ok=True)
                            (outd / f"{moment}_panel{sid}.json").write_text(json.dumps(res.__dict__, ensure_ascii=False, indent=2), encoding="utf-8")
                            # actualizar salud
                            pkey = f"panel{sid}"
                            ph = health.get(pkey, {})
                            ph.update({"last": res.__dict__, "last_moment": moment, "ts": time.time()})
                            health[pkey]= ph
                        except Exception as e:
                            pass
                HEALTH_P.write_text(json.dumps(health, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception:
            pass
        time.sleep(30)

if __name__ == "__main__":
    run()
