
import math, random
class DragModel:
    def __init__(self, base_load_w: float = 60.0, k: float = 25.0): self.base = base_load_w; self.k = k
    def power_load(self, v_kn: float, sea_state: int = 2) -> float: return self.base*(1.0+0.05*sea_state) + self.k*(v_kn**2)
class PropulsionModel:
    def draw(self, v_kn: float) -> float: return 25.0*(v_kn**2)
class Ocean:
    def __init__(self, cur_kn: float = 0.2, cur_dir_deg: float = 45.0): self.cur_kn=cur_kn; self.cur_dir_deg=cur_dir_deg
    def eff_current(self): return self.cur_kn, self.cur_dir_deg
def maybe_fault_drop(point, pct: float) -> bool:
    return (random.random()*100.0) < pct
def replan_around_bbox(path, bbox):
    if not bbox: return path
    (minx,miny,maxx,maxy)=bbox; out=[path[0]]
    for i in range(1,len(path)):
        a=out[-1]; b=path[i]
        crosses = (min(a[0],b[0])<=maxy and max(a[0],b[0])>=miny and min(a[1],b[1])<=maxx and max(a[1],b[1])>=minx)
        if crosses: out.append((maxy+0.01, maxx+0.01))
        out.append(b)
    return out
