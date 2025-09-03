from dataclasses import dataclass
from typing import Dict, Tuple
import math

@dataclass
class BMSState:
    soc: float = 0.7       # 0..1
    soh: float = 0.98      # 0..1 (capacidad relativa)
    sor: float = 0.98      # 0..1 (salud resistencia: 1 = baja Rint)
    r_int_mohm: float = 30 # mΩ nominal
    cap_wh: float = 15000  # Wh nominal pack
    temp_c: float = 25.0

OCV_TABLE = [
    (0.0, 3.0), (0.1, 3.4), (0.2, 3.55), (0.3, 3.65), (0.4, 3.72),
    (0.5, 3.77), (0.6, 3.82), (0.7, 3.87), (0.8, 3.95), (0.9, 4.02), (1.0, 4.15)
]

def ocv_from_soc(soc: float) -> float:
    soc = max(0.0,min(1.0,soc))
    for i in range(1,len(OCV_TABLE)):
        s0,v0 = OCV_TABLE[i-1]; s1,v1 = OCV_TABLE[i]
        if soc<=s1:
            t = (soc-s0)/(s1-s0) if s1>s0 else 0
            return v0 + t*(v1-v0)
    return OCV_TABLE[-1][1]

def update(state: BMSState, meas: Dict[str,float]) -> BMSState:
    """EKF ligero aproximado: corrige SoC por (Vmeas - I*Rint) vs OCV(SOC). Actualiza SoH/SoR por deriva lenta."""
    i_a = float(meas.get('current_a', 0.0))
    v_v = float(meas.get('voltage_v',  ocv_from_soc(state.soc)))
    dt_h = float(meas.get('dt_s', 1.0))/3600.0
    # Predicción por coulomb counting
    wh_draw = v_v * i_a * dt_h
    soc_pred = state.soc - wh_draw / max(1.0, state.cap_wh * max(0.1, state.soh))
    # Corrección por OCV
    v_est = ocv_from_soc(max(0.0,min(1.0,soc_pred))) - i_a * (state.r_int_mohm/1000.0)
    dv = v_v - v_est
    soc_corr = soc_pred + 0.08 * dv  # ganancia simple
    # Boundaries
    soc_corr = max(0.0, min(1.0, soc_corr))
    # Degradación lenta: si para misma I hay mayor ΔV, aumenta Rint → baja SoR
    r_obs = abs(dv)/max(1e-3, abs(i_a)) if abs(i_a)>0.5 else state.r_int_mohm/1000.0
    r_int = 0.999*state.r_int_mohm/1000.0 + 0.001*r_obs
    sor = max(0.5, min(1.0, (state.r_int_mohm/1000.0)/max(1e-3, r_int)))
    # Capacidad efectiva decae lentamente si ciclos profundos o temp alta
    soh = max(0.6, min(1.0, state.soh - 1e-5*abs(i_a) - 1e-6*max(0.0, state.temp_c-30.0)))
    return BMSState(soc=soc_corr, soh=soh, sor=sor, r_int_mohm=r_int*1000.0, cap_wh=state.cap_wh, temp_c=state.temp_c)

def autonomy_hours(state:BMSState, avg_w: float) -> float:
    wh = state.cap_wh * state.soh * state.soc
    return max(0.0, wh / max(1.0, avg_w))
