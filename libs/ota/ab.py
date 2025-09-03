from __future__ import annotations

"""Nereus lib module: libs/ota/ab.py. Auto-added docstring to improve coverage."""

import json, pathlib, time, hashlib
STATE = pathlib.Path("data/ota/state.json")
def _load()->dict:
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding='utf-8'))
        except Exception: pass
    return {"active":"A","staged":None,"last_ok":None,"boot_counter":0}
def _save(st:dict):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(st, indent=2), encoding='utf-8')
def stage(slot:str, sha256:str)->dict:
    st=_load(); st["staged"]={"slot":slot,"sha256":sha256,"ts":time.time()}; _save(st); return st
def boot_success()->dict:
    st=_load(); st["last_ok"]=st.get("active"); st["boot_counter"]=0; _save(st); return st
def boot_attempt()->dict:
    st=_load(); st["boot_counter"]=st.get("boot_counter",0)+1; _save(st); return st
def commit()->dict:
    st=_load()
    if not st.get("staged"): return {"ok":False,"error":"nothing staged"}
    st["active"]=st["staged"]["slot"]; st["staged"]=None; st["boot_counter"]=0; _save(st); return {"ok":True,"state":st}
def rollback()->dict:
    st=_load(); prev=st.get("last_ok")
    if not prev: return {"ok":False,"error":"no last_ok"}
    st["active"]=prev; st["staged"]=None; _save(st); return {"ok":True,"state":st}
def verify_image(bytes_blob:bytes, expected_sha:str)->bool:
    h=hashlib.sha256(bytes_blob).hexdigest()
    return h==expected_sha.lower()
