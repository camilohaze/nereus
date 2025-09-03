from typing import Dict, Any
import math, os
try:
    import netCDF4 as nc
except Exception:
    nc=None

class EnergyWaveForecaster:
    def __init__(self, model_dir='data/models'): self.model_dir=model_dir
    def _cs(self, hour): return 800.0*max(0.0, math.sin((hour-6)/12*math.pi))
    def predict(self, telem: Dict[str,Any]) -> Dict[str,Any]:
        irr=self._cs(float(telem.get('local_hour',12))); hs=0.8
        if nc is not None:
            for fn in ('irradiance.nc','waves.nc'):
                p=os.path.join(self.model_dir,fn)
                if os.path.exists(p):
                    try:
                        ds=nc.Dataset(p)
                        for var in ds.variables:
                            name=var.lower()
                            if name.startswith('sw') or 'irr' in name: irr=float(ds.variables[var][0].mean())
                            if 'hs' in name: hs=float(ds.variables[var][0].mean())
                        ds.close()
                    except Exception: pass
        pv_wp=6*45; eff=0.75
        eb=(irr/1000.0)*pv_wp*eff
        return {'irr_wm2':irr,'hs_m':hs,'energy_balance_wh_h':eb}



import numpy as np

def build_forecast(ts_hours, irradiance_wm2=None, clouds_frac=None, temp_c=25.0):
    """Construye forecast horario simple. Si no hay irradiancia, aproxima con claro-cielo.
    ts_hours: lista de timestamps (horas UNIX o índices 0..N-1)
    irradiance_wm2: array opcional de GHI
    clouds_frac: [0..1] fracción de nubosidad
    temp_c: temperatura ambiente
    """
    n = len(ts_hours)
    h = np.arange(n, dtype=float)
    # modelo claro-cielo simplificado: campana entre 6h y 18h
    base = np.clip(1 - ((h-12.0)/6.0)**2, 0, 1)
    ghi = np.asarray(irradiance_wm2, dtype=float).ravel() if irradiance_wm2 is not None else (1000.0*base)
    if clouds_frac is not None:
        cf = np.clip(np.asarray(clouds_frac, dtype=float).ravel(), 0, 1)
        if cf.size != ghi.size: cf = np.resize(cf, ghi.shape)
        ghi = ghi*(1-0.75*cf)  # atenuación simple por nubes
    temp_c = float(temp_c)
    return {"t": ts_hours, "ghi": ghi.tolist(), "temp_c": temp_c}

def forecast_pv_wh(forecast, panel_watts=45.0, area_m2=0.3, eta_cell=0.21, temp_coeff=-0.003):
    """Estima Wh por hora de PV para 6 paneles idénticos con curvatura IBC.
    Usa GHI y temperatura con un modelo lineal por temperatura.
    """
    ghi = np.asarray(forecast["ghi"], dtype=float) # W/m2
    # potencia por panel (Wp * factor irradiancia * ajuste temperatura)
    t = float(forecast.get("temp_c",25.0))
    temp_factor = 1.0 + temp_coeff*(t-25.0)
    # potencia cruda por panel por hora ~ ghi * area * eta
    p_panel = (ghi * area_m2 * eta_cell) * temp_factor
    # limitar por potencia nominal de panel (45–50 W típico)
    p_panel = np.minimum(p_panel, panel_watts)
    # 6 paneles
    p_total = 6.0 * p_panel  # W por hora (aprox)
    wh = p_total  # ~Wh por hora asumiendo 1h por paso
    return wh.tolist()

def forecast_soc_24h(soc_now, capacity_wh, pv_wh_series, load_wh_series):
    """Proyecta SOC 24h discreto: SOC(t+1)=SOC(t)+PV-Load (saturado 0..cap).
    pv_wh_series y load_wh_series deben tener la misma longitud.
    """
    pv = np.asarray(pv_wh_series, dtype=float)
    ld = np.asarray(load_wh_series, dtype=float)
    assert pv.size == ld.size, "pv/load size mismatch"
    soc = float(soc_now)*capacity_wh
    out=[]
    for k in range(pv.size):
        soc = soc + pv[k] - ld[k]
        soc = max(0.0, min(capacity_wh, soc))
        out.append(soc/capacity_wh)
    return out
