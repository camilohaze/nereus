from dataclasses import dataclass
import numpy as np

@dataclass
class HydroSetpoint:
    left_w: float
    right_w: float
    net_gain_w: float

def optimal_setpoint(speed_kn: float, sea_state: int) -> HydroSetpoint:
    """Optimiza potencia de hidro por velocidad y estado de mar (modelo simple)."""
    v = max(0.0, speed_kn)
    k = 0.6 + 0.1 * max(0, sea_state - 3)  # drag
    a = 35.0  # W/kn por turbina
    w_grid = np.linspace(0, 60, 31)
    best = (0.0, 0.0, -1e9)
    for w in w_grid:
        gen = a * v - 0.15 * w
        drag = k * (v ** 3) * (w / 60.0) * 0.08
        net = 2 * gen - drag
        if net > best[2]:
            best = (float(w), float(w), float(net))
    return HydroSetpoint(*best)



import numpy as np

def optimal_load(speed_kn, sea_state=2, rpm_nom=1200, gen_curve=None, drag_coeff=0.6):
    """Carga óptima (0..1) para maximizar Wh netos (gen - drag) a dada velocidad.
    gen_curve: callable(load)->Watts generados por turbina (para 1 turbina).
    Si no se entrega, usa curva convexa simple.
    """
    v = float(speed_kn)
    if gen_curve is None:
        def gen_curve(l):
            # 0..1 → vatios (forma típica: aumenta con carga, saturación arriba)
            return 75.0*(1 - np.exp(-4*l))
    loads = np.linspace(0,1,41)
    # modelo drag neto simplificado: proporcional a velocidad^3 y carga
    drag_w = (drag_coeff * (v**3)) * loads
    pgen = np.array([gen_curve(l) for l in loads])  # 1 turbina
    net = pgen - drag_w
    k = int(np.argmax(net))
    return {"load_opt": float(loads[k]), "pgen": float(pgen[k]), "drag": float(drag_w[k]), "pnet": float(net[k])}
