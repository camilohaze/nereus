"""Nereus lib module: libs/audit/log.py. Auto-added docstring to improve coverage."""

import hashlib, json, pathlib, time
BASE=pathlib.Path("data/audit"); BASE.mkdir(parents=True, exist_ok=True)
LOG=BASE/"audit.log"

def _last_hash():
    if not LOG.exists(): return "0"*64
    lines = LOG.read_text(encoding='utf-8').splitlines()
    last = lines[-1] if lines else ""
    if not last: return "0"*64
    try:
        rec=json.loads(last); return rec.get('hash',"0"*64)
    except Exception:
        return "0"*64

def record(action:str, meta:dict):
    prev=_last_hash(); ts=time.time()
    entry={'ts':ts,'action':action,'meta':meta,'prev':prev}
    raw=json.dumps(entry, sort_keys=True).encode('utf-8')
    h=hashlib.sha256(raw).hexdigest(); entry['hash']=h
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry)+"\n")
    return h
