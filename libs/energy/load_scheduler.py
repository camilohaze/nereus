from dataclasses import dataclass
from typing import Dict, List, Tuple

@dataclass
class LoadWindow:
    start_h: int
    end_h: int
    reason: str  # 'solar' | 'hydro'
    wh_budget: float

class LoadScheduler:
    """
    Programa cargas no-críticas (payload, CPU intensivo, logs grandes) en ventanas con balance energético positivo.
    """
    def __init__(self, soc_floor=0.25, reserve_wh=200):
        self.soc_floor = soc_floor
        self.reserve_wh = reserve_wh

    def windows(self, forecast_eb: List[float]) -> List[LoadWindow]:
        wins: List[LoadWindow] = []
        cur=None; acc=0.0
        for i,eb in enumerate(forecast_eb):
            if eb>0:
                if cur is None:
                    cur = [i, i+1]
                    acc = eb
                else:
                    cur[1] = i+1
                    acc += eb
            else:
                if cur:
                    wins.append(LoadWindow(cur[0], cur[1], "solar", acc))
                    cur=None; acc=0.0
        if cur:
            wins.append(LoadWindow(cur[0], cur[1], "solar", acc))
        return wins

    def schedule(self, telem: Dict, fc_series: List[Dict], loads: Dict[str,float]) -> Dict[str, List[Tuple[int,float]]]:
        soc = float(telem.get('soc',0.5))
        wh_av = float(telem.get('wh_avail',0.0))
        if soc<self.soc_floor or wh_av<self.reserve_wh:
            return {k:[] for k in loads}

        eb = [float(x.get('energy_balance_wh_h',0.0)) for x in fc_series]
        wins = self.windows(eb)
        plan = {k:[] for k in loads}
        remaining = dict(loads)
        for w in wins:
            budget = w.wh_budget
            h = int(w.start_h)
            while budget>0 and any(v>0 for v in remaining.values()) and h<int(w.end_h):
                for k in list(remaining.keys()):
                    if remaining[k]<=0: continue
                    use = min(remaining[k], max(10.0, eb[h]*0.5))
                    plan[k].append((h, use))
                    remaining[k]-=use
                    budget-=use
                h+=1
        return plan
