from dataclasses import dataclass

@dataclass
class TimeWindow:
    start_s: int
    end_s: int
    cost: float

def apply_time_windows(base_cost: float, windows, t_s: int) -> float:
    c = base_cost
    for w in windows or []:
        if w.start_s <= t_s <= w.end_s:
            c += w.cost
    return c
