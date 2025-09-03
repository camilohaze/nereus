import json, pathlib, math, csv, statistics, time
from typing import List, Tuple, Optional

DATA_DIR = pathlib.Path("data/forecast")
DATA_DIR.mkdir(parents=True, exist_ok=True)

def load_irradiance_csv(path: str | pathlib.Path) -> List[Tuple[float, float]]:
    """Lee CSV con columnas: epoch, ghi_wm2."""
    pts: List[Tuple[float, float]] = []
    with open(path, newline="") as fh:
        rd = csv.DictReader(fh)
        for r in rd:
            try:
                pts.append((float(r["epoch"]), float(r["ghi_wm2"])))
            except Exception:
                continue
    return pts

def clear_sky_estimate(lat: float, lon: float, day_of_year: int) -> float:
    # Modelo simple para fallback (no crítico en precisión)
    return max(0.0, 800.0 * math.sin(math.pi * (day_of_year / 365.0)))

def _try_load_default_series() -> Optional[List[Tuple[float, float]]]:
    path = DATA_DIR / "irradiance_today.csv"
    if path.exists():
        try:
            return load_irradiance_csv(path)
        except Exception:
            return None
    return None

def forecast_pv_wh_real(panel_watts: float, n_panels: int, eff: float, series: Optional[List[Tuple[float, float]]] = None) -> float:
    """Integra irradiancia (W/m^2) -> Wh aproximados del día.
    - Si `series` no se provee, intenta DATA_DIR/'irradiance_today.csv'.
    - Si no existe, usa un fallback de claro-cielo aproximado: 5.5 h de sol pico.
    """
    area_m2 = (panel_watts * n_panels) / 200.0  # ~200 W/m^2 referencia panel curvo
    if series is None:
        series = _try_load_default_series()
    if not series:
        # fallback claro-cielo: 5.5 h sol pico * potencia * eficiencia
        return float(panel_watts) * float(n_panels) * float(eff) * 5.5
    # Integración trapezoidal sobre irradiancia
    wh = 0.0
    for (t1, g1), (t2, g2) in zip(series[:-1], series[1:]):
        dt_h = max(0.0, (t2 - t1) / 3600.0)
        ghi = (g1 + g2) / 2.0
        p_w = ghi * area_m2 * float(eff) * 0.85  # pérdidas BOS
        wh += p_w * dt_h
    return float(wh)

def project_soc_24h_real(soc_now: float, daily_wh: float, load_w: float, batt_wh: float) -> float:
    net_wh = float(daily_wh) - (float(load_w) * 24.0)
    soc = max(0.0, min(100.0, float(soc_now) + (net_wh / float(batt_wh)) * 100.0))
    return float(soc)
