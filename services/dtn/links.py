
import pathlib, time, random, json
from .coder import compress_payload, effective_loss
CFG_PATH=pathlib.Path("data/dtn/links.json")
BASE=pathlib.Path("data/dtn/links")
BASE.mkdir(parents=True, exist_ok=True)

def _cfg():
    try:
        return json.loads(CFG_PATH.read_text(encoding='utf-8'))
    except Exception:
        return {"links":{"lora":{"bps":500,"loss":0.08,"quota":{"1":2,"2":2,"3":2,"4":1,"5":1}}}, "preempt": True}

def send(link:str, payload:bytes, priority:int=3)->dict:
    cfg_all=_cfg(); cfg=cfg_all["links"].get(link) or list(cfg_all["links"].values())[0]
    pol = cfg.get('policy',{}).get(str(priority), cfg.get('policy',{}).get('3', {'compress':'none','fec':0}))
    payload = compress_payload(payload, pol.get('compress','none'))
    _loss = effective_loss(cfg.get('loss',0.1), int(pol.get('fec',0)))
    loss=cfg.get("loss",0.1); bps=max(1,int(cfg.get("bps",500)))
    time.sleep(len(payload)/bps)
    lost = (random.random() < _loss)
    p=(BASE/link); p.mkdir(parents=True, exist_ok=True)
    out=(p/f"{int(time.time()*1000)}.bin")
    if not lost:
        out.write_bytes(payload)
    return {"ok": not lost, "path": str(out), "link": link}
