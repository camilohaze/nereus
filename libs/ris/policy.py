from dataclasses import dataclass
from typing import Dict, Optional

@dataclass
class LinkStats:
    name: str
    up: bool
    latency_ms: float = 9999.0
    loss_pct: float = 100.0
    bandwidth_kbps: float = 0.0
    cost: float = 10.0         # costo relativo (menor es mejor)
    priority: int = 5          # 1 = más prioritario
    jitter_ms: float = 0.0

def score_link(s: LinkStats, weights=None) -> float:
    """
    Heurística RIS: menor score = mejor
    weights: dict con ponderaciones (lat, loss, bw, cost, prio, jitter).
    """
    if not s.up:
        return 1e9
    w = {"lat":0.35,"loss":0.25,"bw":0.2,"cost":0.1,"prio":0.07,"jitter":0.03}
    if weights: w.update(weights)
    # Normalizaciones básicas
    lat = min(1000.0, s.latency_ms)/1000.0
    loss = min(100.0, s.loss_pct)/100.0
    bw = 1.0 - min(2000.0, max(0.0, s.bandwidth_kbps))/2000.0   # más bw → menor penalización
    cost = min(10.0, max(0.0, s.cost))/10.0
    prio = min(10, max(1, s.priority))/10.0
    jit = min(500.0, s.jitter_ms)/500.0
    return (w["lat"]*lat + w["loss"]*loss + w["bw"]*bw + w["cost"]*cost + w["prio"]*prio + w["jitter"]*jit)

def choose_best(links: Dict[str, LinkStats], weights=None) -> Optional[str]:
    best = None
    best_score = 1e9
    for name, st in links.items():
        sc = score_link(st, weights)
        if sc < best_score:
            best_score = sc; best = name
    return best
