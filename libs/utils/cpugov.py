"""Nereus lib module: libs/utils/cpugov.py. Auto-added docstring to improve coverage."""

import os, time
def eco_mode(enable: bool=True): 
    # Simula gov: niceness y bandera global
    try:
        os.nice(5 if enable else 0)
    except Exception:
        pass
    os.environ['NEREUS_ECO'] = '1' if enable else '0'
    return {"eco": bool(enable)}
def auto_by_energy(soc: float, solar_forecast_wh: float, alpha: float=0.4, beta: float=500.0)->dict:
    enable = (soc < alpha*100.0) or (solar_forecast_wh < beta)
    return eco_mode(enable)
