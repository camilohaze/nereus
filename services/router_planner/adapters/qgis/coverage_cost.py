# Coverage-aware cost: combine base cost with coverage penalties from {cell, sat, gnss} layers.
# The actual raster/vector sources must be prepared separately and referenced in config.
from typing import Dict

def cost_with_coverage(base: float, cov: Dict[str, float], weights: Dict[str, float]) -> float:
    # cov: {'cell':0..1, 'sat':0..1, 'gnss':0..1} where 1=excelente, 0=pobre
    # weights: penalties (>=0). Higher weight => más penalización si cobertura baja.
    penalty = 0.0
    for k in ("cell","sat","gnss"):
        v = cov.get(k, 1.0)
        w = weights.get(k, 0.0)
        penalty += (1.0 - v) * w
    return max(0.0, base + penalty)
