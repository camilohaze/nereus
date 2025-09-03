
import json, pathlib, time
STATE=pathlib.Path("data/dtn/state.json"); STATE.parent.mkdir(parents=True, exist_ok=True)
def load(): 
    if STATE.exists(): return json.loads(STATE.read_text(encoding='utf-8'))
    return {}
def save(obj): STATE.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')
def mark_retry(bundle:str, now:float, retries:int):
    st=load(); st.setdefault('bundles',{})[bundle]={'next_attempt': now + min(600, 2**min(10,retries)), 'retries': retries}
    save(st)
def can_send(bundle:str, now:float)->bool:
    st=load(); b=st.get('bundles',{}).get(bundle)
    return True if b is None else (now >= b.get('next_attempt',0))
def clear(bundle:str):
    st=load(); st.get('bundles',{}).pop(bundle, None); save(st)
