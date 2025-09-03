from typing import List, Tuple
import math

def ewma(values: List[float], alpha: float=0.3) -> float:
    if not values:
        return 0.0
    s = values[0]
    for v in values[1:]:
        s = alpha*v + (1-alpha)*s
    return s

def predict_runtime_minutes(power_in_w: List[float], power_out_w: List[float], soc_wh: float) -> float:
    """Predice minutos restantes con un modelo simple (EWMA de potencia neta)."""
    pin = ewma(power_in_w) if power_in_w else 0.0
    pout = ewma(power_out_w) if power_out_w else 0.0
    net = pin - pout  # negativo si consumimos más de lo que entra
    if net >= -1e-6:
        # consumo marginal ~0 => sostén largo; retornar un límite alto pero razonable
        return 24*60.0
    net_abs = abs(net)
    hours = soc_wh / net_abs
    return max(0.0, hours*60.0)
