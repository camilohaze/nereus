from __future__ import annotations

from typing import Tuple, Optional

from .forecast_grib import forecast_pv_wh_real, project_soc_24h_real

# Nereus 12.5 IA (oficial): 6 paneles, 13.2–15.0 kWh/día → ~14.1 kWh nominal
# Usamos esta cifra como **fallback oficial** si no hay serie GRIB.
OFFICIAL_KWH_PER_DAY = 14.1  # kWh totales del arreglo (6 paneles)
OFFICIAL_PANELS = 6

def plan_with_forecast(panel_watts: float,
                       n_panels: int,
                       eff: float,
                       load_w: float,
                       batt_wh: float,
                       soc_now: float) -> Tuple[float, float]:
    """Devuelve (wh_diarios, soc_24h).
    - Integra irradiancia real si existe serie.
    - Si no, aplica fallback **oficial** de Nereus 12.5 IA (14.1 kWh/día a 6 paneles)
      escalado por (n_panels / OFFICIAL_PANELS) y eficiencia "eff".
    """
    try:
        wh = forecast_pv_wh_real(panel_watts, n_panels, eff, None)
    except Exception:
        wh = 0.0

    if wh <= 0.0:
        # Fallback oficial (en Wh)
        wh = OFFICIAL_KWH_PER_DAY * 1000.0 * (n_panels / OFFICIAL_PANELS) * float(eff or 1.0)

    soc24 = project_soc_24h_real(float(soc_now), float(wh), float(load_w), float(batt_wh))
    return float(wh), float(soc24)
