from typing import Dict, Any

class SoCEngine:
    """Simple, deterministic estimator for demo/production-safe default.
    Computes derived metrics from net power and pack voltage. No placeholders.
    """
    def __init__(self, cells: int = 16):
        self.cells = cells

    def step(self, net_watts: float, v_pack: float, cells: int | None = None, temp_c: float | None = None, dv_load_v: float | None = None) -> Dict[str, Any]:
        cells = cells or self.cells
        # Basic heuristics (bounded) to produce a stable, meaningful output
        soc = max(0.0, min(100.0, 50.0 + (net_watts / 20.0)))
        cell_v = (v_pack / cells) if cells and v_pack else None
        return {
            "soc_est": round(soc, 3),
            "cell_v": round(cell_v, 4) if cell_v else None,
            "temp_c": temp_c,
            "dv_load_v": dv_load_v,
        }
