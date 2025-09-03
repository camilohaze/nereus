from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Any, Tuple

@dataclass(frozen=True)
class GatePolicy:
    payload_max: float = 50.0       # kg, carga útil máxima
    depth_hard: float = 20.0        # m, límite físico (no superar)
    depth_abort: float = 19.0       # m, gatilla ABORT preventivo
    soc_floor: float = 0.15         # fraction, no lanzar si por debajo
    min_links: int = 1              # enlaces de comunicación mínimos
    energy_horizon_h: float = 2.0   # previsión energética mínima horas

class HealthGate:
    def __init__(self, policy: GatePolicy | None = None):
        self.p = policy or GatePolicy()

    def check(self, state: Dict[str, Any]) -> Tuple[bool, Dict[str, str]]:
        """Evalúa un dict de estado y retorna (ok, razones).
        Razones incluye claves con la causa concreta de fallo/alerta.
        """
        a: Dict[str, str] = {}
        # Carga útil
        payload = float(state.get('payload_kg', 0.0))
        if payload > self.p.payload_max:
            a['payload'] = 'excede_max'
        # Profundidad
        d = float(state.get('depth_m', 0.0))
        if d > self.p.depth_hard:
            a['depth'] = f'>{self.p.depth_hard}'
        elif d > self.p.depth_abort:
            a['abort'] = 'depth_abort'
        # Batería
        soc = float(state.get('soc', 0.0))
        if soc < self.p.soc_floor:
            a['soc'] = 'below_floor'
        # Enlaces
        links = int(state.get('links', 0))
        if links < self.p.min_links:
            a['links'] = 'insuficientes'
        ok = len(a) == 0
        return ok, a

DEFAULT_GATE = GatePolicy()
