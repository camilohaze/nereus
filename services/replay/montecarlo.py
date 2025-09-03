
import random, statistics
def run(samples:int=200, base_time_h:float=10.0, base_soc:float=60.0)->dict:
    times=[]; socs=[]
    for _ in range(samples):
        t = random.gauss(base_time_h, base_time_h*0.1)  # ±10%
        s = max(0.0, min(100.0, random.gauss(base_soc, 8.0)))
        times.append(t); socs.append(s)
    return {
        "time_h": {"mean":statistics.mean(times),"p95":statistics.quantiles(times,n=20)[18]},
        "soc_end": {"mean":statistics.mean(socs),"p05":statistics.quantiles(socs,n=20)[0]}
    }
