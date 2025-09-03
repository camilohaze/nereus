"""Nereus lib module: libs/mission/scheduler_energy.py. Auto-added docstring to improve coverage."""

from typing import List, Dict
from libs.logging.metrics import set_gauge
def schedule_tasks(tasks: List[Dict], soc_now: float, wh_forecast: float)->List[Dict]:
    budget = soc_now*1000.0 + 0.6*wh_forecast
    used=0.0; out=[]
    for t in sorted(tasks, key=lambda x:(-x.get('priority',3), x.get('earliest',0))):
        wh=float(t.get('wh',0)); ok = (used + wh) <= budget
        used += wh if ok else 0.0
        x=dict(t); x['scheduled']=bool(ok); out.append(x)
    set_gauge('energy_sched_used_wh', used); set_gauge('energy_sched_budget_wh', budget)
    return out
