from typing import List,Dict,Any
import zlib,json,time
from services.dtn.fec import build_fec_burst
from libs.ris.prioritizer import voi_score
def _delta(cur:Dict[str,Any],prev:Dict[str,Any])->Dict[str,Any]:
    if not prev: return cur
    return {k:v for k,v in cur.items() if k not in prev or prev[k]!=v}
class DTNScheduler:
    def __init__(self): self.last={}
    def build_batch(self, packets: List[Dict[str,Any]], budget_bytes=8000)->bytes:
        pk=sorted(packets,key=voi_score,reverse=True); out=[]; tot=0
        for p in pk:
            key=p.get('key',str(time.time()))
            d=_delta(p,self.last.get(key,{}))
            raw=json.dumps({'k':key,'d':d}).encode('utf-8')
            comp=zlib.compress(raw,6)
            if tot+len(comp)>budget_bytes: continue
            out.append(comp); tot+=len(comp); self.last[key]=p
        fec_burst = build_fec_burst(out)
        return b''.join(fec_burst)
