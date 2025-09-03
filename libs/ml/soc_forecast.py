"""Nereus lib module: libs/ml/soc_forecast.py. Auto-added docstring to improve coverage."""

def soc_24h(soc_now: float, wh_forecast: float, capacity_wh: float = 1000.0)->float:
    soc = soc_now + (wh_forecast/capacity_wh)*100.0 - 5.0
    return max(0.0, min(100.0, soc))
