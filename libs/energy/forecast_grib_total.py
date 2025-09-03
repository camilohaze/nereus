from typing import Dict, Any, Tuple, Optional, List
import math, os
try:
    import netCDF4 as nc
except Exception:
    nc=None

def _cs_irr(hour: float)->float:
    return 800.0*max(0.0, math.sin((hour-6)/12*math.pi))

class GribEnergyForecaster:
    def __init__(self, model_dir='data/models'):
        self.model_dir=model_dir
        self.ds_irr=None; self.ds_curr=None

    def load(self):
        if nc is None: return
        irr_p = os.path.join(self.model_dir,'irradiance.nc')
        cur_p = os.path.join(self.model_dir,'currents.nc')
        if os.path.exists(irr_p):
            try: self.ds_irr = nc.Dataset(irr_p)
            except Exception: self.ds_irr=None
        if os.path.exists(cur_p):
            try: self.ds_curr = nc.Dataset(cur_p)
            except Exception: self.ds_curr=None

    def irradiance(self, lat: float, lon: float, hour_local: float)->float:
        if self.ds_irr is not None:
            try:
                # Busca la primera variable que parezca irradiancia
                for var in self.ds_irr.variables:
                    name = var.lower()
                    if name.startswith('sw') or 'irr' in name:
                        arr = self.ds_irr.variables[var][:]
                        return float(arr.mean())
            except Exception: pass
        return _cs_irr(hour_local)

    def currents(self, lat: float, lon: float)->Tuple[float,float]:
        if self.ds_curr is not None:
            try:
                u=None; v=None
                for var in self.ds_curr.variables:
                    name = var.lower()
                    if name.startswith('u') and 'curr' in name: u = self.ds_curr.variables[var][:]
                    if name.startswith('v') and 'curr' in name: v = self.ds_curr.variables[var][:]
                if u is not None and v is not None:
                    return float(u.mean()), float(v.mean())
            except Exception: pass
        return (0.0, 0.0)

def eta_energy(route: Dict[str,Any], v_through_water_kn: float, start_hour_local: float, pv_wp: float=270.0, pv_eff: float=0.75)->Dict[str,Any]:
    """ Calcula ETA (h) y energía neta (Wh) a lo largo de una ruta GeoJSON LineString.
    v_through_water_kn: velocidad respecto al agua (kn). """
    coords: List[List[float]] = route['geometry']['coordinates']
    if len(coords)<2: return {'eta_h':0.0,'wh_net':0.0,'samples':[]}
    F = GribEnergyForecaster(); F.load()
    # modelo simple de consumo: P = a*v^3 + base
    a = 20.0; base = 40.0  # W, coeficientes nominales
    wh_net = 0.0; t_h = 0.0; samples=[]
    for i in range(len(coords)-1):
        x0,y0 = coords[i]; x1,y1 = coords[i+1]
        dx = x1-x0; dy = y1-y0
        seg_nm = math.hypot(dx,dy)*60.0  # aprox to NM (muy simplificado)
        if seg_nm<=1e-6: continue
        # componente de corriente
        u,v = F.currents((y0+y1)/2, (x0+x1)/2)  # m/s
        cur_kn = math.hypot(u,v)*1.94384
        # proyecto corriente a rumbo del segmento
        seg_ang = math.atan2(dy,dx)
        cur_ang = math.atan2(v,u)
        along = cur_kn*math.cos(seg_ang-cur_ang)
        v_gnd = max(0.3, v_through_water_kn + along)
        dt_h = seg_nm / v_gnd
        # energía
        hour_mid = (start_hour_local + t_h + dt_h/2.0) % 24.0
        irr = F.irradiance((y0+y1)/2, (x0+x1)/2, hour_mid)
        pv_in = (irr/1000.0)*pv_wp*pv_eff  # Wh/h
        cons_w = a*(v_through_water_kn**3) + base
        wh = (pv_in - cons_w) * dt_h
        wh_net += wh; t_h += dt_h
        samples.append({'seg':i,'v_gnd_kn':v_gnd,'irr_wm2':irr,'wh_net_cum':wh_net,'t_h_cum':t_h})
    return {'eta_h':t_h,'wh_net':wh_net,'samples':samples}
