from __future__ import annotations


import time, json, pathlib, math, os, requests, threading
from typing import Optional, Dict, Any, List

CFG_P = pathlib.Path("data/configs/docking.yaml")
RUNTIME = pathlib.Path("data/runtime"); RUNTIME.mkdir(parents=True, exist_ok=True)
STATE_P = RUNTIME/"docking_state.json"
JOB_P = RUNTIME/"docking_job.json"

TELEM_NDJSON = pathlib.Path("logs/telemetry.ndjson")

AUTOPILOT_URL = os.environ.get("AUTOPILOT_URL","").strip()

def _load_cfg()->dict:
    import yaml
    return yaml.safe_load(CFG_P.read_text(encoding="utf-8"))

def _save_state(st:dict):
    STATE_P.write_text(json.dumps(st, ensure_ascii=False, indent=2), encoding="utf-8")

def _read_job()->Optional[dict]:
    if not JOB_P.exists(): return None
    try: return json.loads(JOB_P.read_text(encoding="utf-8"))
    except: return None

def _cmd_autopilot(speed_kn: float=None, yaw_rate_dps: float=None, heading_deg: float=None, mode: str=None):
    payload = {}
    if speed_kn is not None: payload["speed_kn"]=float(speed_kn)
    if yaw_rate_dps is not None: payload["yaw_rate_dps"]=float(yaw_rate_dps)
    if heading_deg is not None: payload["heading_deg"]=float(heading_deg)
    if mode: payload["mode"]=mode
    if not payload: return
    if AUTOPILOT_URL:
        try:
            requests.post(AUTOPILOT_URL, json=payload, timeout=1.5)
        except Exception:
            pass
    (RUNTIME/"autopilot_cmd.json").write_text(json.dumps({"ts": time.time(), **payload}, ensure_ascii=False), encoding="utf-8")

def _tail_telem(limit:int=200)->List[dict]:
    if not TELEM_NDJSON.exists(): return []
    out=[]
    try:
        with TELEM_NDJSON.open("rb") as f:
            try:
                f.seek(-8192, 2)
            except Exception:
                f.seek(0,0)
            lines = f.readlines()[-limit:]
        for line in lines:
            try:
                j = json.loads(line.decode("utf-8"))
                out.append(j)
            except: pass
    except Exception:
        pass
    return out

def _latest_vision(device_id: str)->Optional[dict]:
    rows = _tail_telem(400)
    rows = [r for r in rows if r.get("device_id")==device_id and "vision" in r.get("payload",{})]
    if not rows: return None
    return rows[-1]["payload"]["vision"]

def _select_target(dets: List[dict], family: str, idv: int)->Optional[dict]:
    cand=[d for d in dets if d.get("family")==family and int(d.get("id",-1))==int(idv)]
    if not cand: return None
    # Elegir el más cercano según tvec (z forward)
    def _dist(d):
        t = d.get("tvec_base") or d.get("tvec")
        if not t: return 1e9
        return math.sqrt(t[0]**2 + t[1]**2 + t[2]**2)
    cand.sort(key=_dist)
    return cand[0]

class DockingFSM:
    def __init__(self):
        self.cfg = _load_cfg()
        self.state = {"mode":"IDLE","since": time.time(), "last_seen": None, "lost_for": 0.0, "progress": 0.0}
        self.job = None
        _save_state(self.state)

    def start(self, target: Optional[dict]=None):
        self.job = {"started_ts": time.time(), "target": target or self.cfg.get("target",{})}
        self.state.update({"mode":"SEARCH","since": time.time(), "progress": 0.0})
        _save_state(self.state)

    def stop(self):
        self.state.update({"mode":"IDLE","since": time.time()})
        _save_state(self.state)
        _cmd_autopilot(speed_kn=0.0, yaw_rate_dps=0.0, mode="idle")

    def step(self):
        job = _read_job()
        if job and self.state["mode"]=="IDLE":
            # iniciar
            self.start(job.get("target"))
        elif (not job) and self.state["mode"]!="IDLE":
            # detener
            self.stop(); return

        if self.state["mode"]=="IDLE": return

        cfg=self.cfg; dev=cfg.get("device_id")
        vis = _latest_vision(dev)
        now=time.time()

        thr = cfg.get("thresholds",{})
        speeds = cfg.get("speeds",{})
        gains = cfg.get("gains",{})
        loiter = cfg.get("loiter",{})

        # manejo de pérdida
        if vis and "detections" in vis:
            tgt = _select_target(vis["detections"], self.job["target"].get("family","apriltag"), int(self.job["target"].get("id",0)))
        else:
            tgt=None

        if tgt:
            self.state["last_seen"]= now
            self.state["lost_for"]= 0.0
            t = tgt.get("tvec_base") or tgt.get("tvec")
            if t is None or len(t)<3: return
            x, y, z = float(t[0]), float(t[1]), float(t[2])  # asumiendo x lateral, y vertical, z adelante
            rng = math.sqrt(x*x + y*y + z*z)
            yaw_err = math.degrees(math.atan2(x, z))  # giro necesario (signo: + izquierda si x>0)
            lat_err = x  # m lateral

            # Transiciones y control
            if self.state["mode"] in ("SEARCH","ALIGN"):
                # control de alineación + avance suave
                v = float(speeds.get("approach_kn",0.6))
                yaw_kp = float(gains.get("yaw_kp",25.0))
                yaw_rate = max(-15.0, min(15.0, yaw_kp * math.radians(yaw_err)))  # clamp ±15 dps
                _cmd_autopilot(speed_kn=v, yaw_rate_dps=yaw_rate, mode="track_marker")
                self.state["mode"]="ALIGN"
                if abs(yaw_err)<=float(thr.get("align_yaw_deg",5.0)) and abs(lat_err)<=float(thr.get("align_lat_m",0.2)):
                    self.state["mode"]="APPROACH"; self.state["since"]=now
            elif self.state["mode"]=="APPROACH":
                v = float(speeds.get("approach_kn",0.6))
                if rng <= float(thr.get("capture_range_m",1.2)):
                    self.state["mode"]="FINAL"; self.state["since"]=now
                yaw_kp = float(gains.get("yaw_kp",25.0))
                yaw_rate = max(-12.0, min(12.0, yaw_kp * math.radians(yaw_err)))
                _cmd_autopilot(speed_kn=v, yaw_rate_dps=yaw_rate, mode="track_marker")
            elif self.state["mode"]=="FINAL":
                v = float(speeds.get("final_kn",0.3))
                yaw_kp = float(gains.get("yaw_kp",25.0))
                yaw_rate = max(-10.0, min(10.0, yaw_kp * math.radians(yaw_err)))
                _cmd_autopilot(speed_kn=v, yaw_rate_dps=yaw_rate, mode="track_marker")
                if rng <= 0.4:
                    self.state["mode"]="DOCKED"; self.state["since"]=now
                    _cmd_autopilot(speed_kn=0.0, yaw_rate_dps=0.0, mode="hold")
            # progreso simple
            maxr=float(thr.get("max_range_m",8.0)); cr=float(thr.get("capture_range_m",1.2))
            self.state["progress"] = float(max(0.0, min(1.0, (maxr-rng)/(maxr-cr+1e-6))))
        else:
            # no target
            last=self.state.get("last_seen")
            lost = (now - last) if last else 1e9
            self.state["lost_for"]= lost
            if lost >= float(thr.get("loss_timeout_s",1.0)):
                if self.state["mode"] not in ("IDLE","DOCKED","LOITER"):
                    # micro-loiter si habilitado
                    if bool(loiter.get("enabled", True)):
                        self.state["mode"]="LOITER"; self.state["since"]=now
                        _cmd_autopilot(speed_kn=float(loiter.get("speed_kn",0.2)), yaw_rate_dps=float(loiter.get("circle_yaw_rate_dps",5.0)), mode="loiter")
                    else:
                        self.state["mode"]="SEARCH"; self.state["since"]=now
                        _cmd_autopilot(speed_kn=float(speeds.get("search_kn",0.8)), yaw_rate_dps=0.0, mode="search")
            # abort por timeout total
            if self.state.get("mode")!="IDLE" and (now - self.state.get("since",now)) > float(thr.get("abort_timeout_s",120.0)):
                self.state["mode"]="ABORT"; self.state["since"]=now
                _cmd_autopilot(speed_kn=0.0, yaw_rate_dps=0.0, mode="abort")

        _save_state(self.state)

def run():
    fsm = DockingFSM()
    # al iniciar, no hace nada hasta que exista docking_job.json
    while True:
        try:
            fsm.step()
        except Exception as e:
            # registra error mínimo
            STATE_P.write_text(json.dumps({"mode":"ERROR","error":str(e),"ts": time.time()}, ensure_ascii=False), encoding="utf-8")
        time.sleep(0.2)

if __name__ == "__main__":
    run()
