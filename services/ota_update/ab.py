
import json, pathlib, time
STATE = pathlib.Path("data/ota/ab_state.json")
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    return json.loads(STATE.read_text(encoding='utf-8')) if STATE.exists() else {"active":"A","boot_ok":True,"last_good":"A"}
def _save(s): STATE.write_text(json.dumps(s, indent=2), encoding='utf-8')
def prepare(slot:str, image:str)->dict:
    s=_load(); s[f"slot_{slot}"]={"image":image,"ts":time.time(),"status":"staged"}; _save(s); return {"ok":True,"state":s}
def activate(slot:str)->dict:
    s=_load(); s["active"]=slot; s["boot_ok"]=False; _save(s); return {"ok":True,"state":s}
def report_boot_ok()->dict:
    s=_load(); s["boot_ok"]=True; s["last_good"]=s.get("active","A"); _save(s); return {"ok":True,"state":s}
def watchdog_commit_or_rollback(timeout_s:float=120.0)->dict:
    s=_load()
    if not s.get("boot_ok"):
        s["active"]=s.get("last_good","A"); s["boot_ok"]=True; _save(s)
        return {"ok":False, "rolled_back_to": s["active"]}
    return {"ok":True,"active": s.get("active")}
