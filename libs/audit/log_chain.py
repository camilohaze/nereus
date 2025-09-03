"""Nereus lib module: libs/audit/log_chain.py. Auto-added docstring to improve coverage."""

import hashlib, json, time, pathlib
LOG=pathlib.Path("data/audit/audit.log"); LOG.parent.mkdir(parents=True, exist_ok=True)
def _last_hash():
    if not LOG.exists(): return "GENESIS"
    try:
        *_, last = LOG.read_text(encoding='utf-8').splitlines()
        return json.loads(last).get('hash','GENESIS')
    except Exception:
        return "GENESIS"
def record(action:str, payload:dict):
    prev=_last_hash()
    entry={'ts': time.time(),'action':action,'payload':payload,'prev':prev}
    h=hashlib.sha256(json.dumps(entry, sort_keys=True).encode('utf-8')).hexdigest()
    entry['hash']=h
    with LOG.open('a', encoding='utf-8') as f:
        f.write(json.dumps(entry)+'\n')
    return h
