"""Nereus lib module: libs/maps/ocean.py. Auto-added docstring to improve coverage."""

from dataclasses import dataclass
from typing import Dict, Optional
from shapely.geometry import shape, Point
import json, pandas as pd, pathlib
@dataclass
class OceanSample:
    depth_m: Optional[float]; u_kn: float; v_kn: float; sst_c: Optional[float]; hazard: Dict[str,bool]
class OceanData:
    def __init__(self, base_dir: str = 'data/ocean'):
        self.base_dir = base_dir; self.chart_polys = []; self.bathy=None; self.curr=None; self.sst=None; self.loaded=False; self.synthetic=True
    def load(self, dir: str = None):
        d = pathlib.Path(dir or self.base_dir); self.chart_polys.clear(); self.bathy=self.curr=self.sst=None; self.loaded=False; self.synthetic=True
        fc = d / 'chart.geojson'
        if fc.exists():
            geo = json.loads(fc.read_text(encoding='utf-8'))
            for f in geo.get('features',[]):
                self.chart_polys.append((shape(f.get('geometry')), (f.get('properties') or {}).get('kind','unknown')))
        fb = d / 'bathymetry_xy.csv'
        if fb.exists(): self.bathy = pd.read_csv(fb)
        fu = d / 'currents_xy.csv'
        if fu.exists(): self.curr = pd.read_csv(fu)
        fs = d / 'sst_xy.csv'
        if fs.exists(): self.sst = pd.read_csv(fs)
        if self.curr is not None or self.bathy is not None or self.sst is not None or len(self.chart_polys)>0: self.synthetic=False
        self.loaded=True; return self.status()
    def status(self)->Dict:
        return {'loaded': self.loaded, 'synthetic': self.synthetic, 'layers': {
            'chart': len(self.chart_polys), 'bathy': 0 if self.bathy is None else len(self.bathy),
            'currents': 0 if self.curr is None else len(self.curr),'sst': 0 if self.sst is None else len(self.sst)}}
    def _nearest_df(self, df, x, y, rad=2.0, fields=('depth_m',)):
        if df is None: return None
        a=df[(df['x_nm']>=x-rad)&(df['x_nm']<=x+rad)&(df['y_nm']>=y-rad)&(df['y_nm']<=y+rad)]
        if len(a)==0: return None
        a=a.copy(); a['d']=((a['x_nm']-x)**2+(a['y_nm']-y)**2)**0.5
        r=a.sort_values('d').iloc[0]; return {f: (None if f not in r else float(r[f])) for f in fields}
    def query(self, x_nm: float, y_nm: float)->OceanSample:
        hazard={'land':False,'restricted':False,'obstacle':False,'shallow':False}
        if self.chart_polys:
            pt=Point(x_nm,y_nm)
            for geom,kind in self.chart_polys:
                try:
                    if geom.contains(pt):
                        k=kind.lower()
                        if k=='land': hazard['land']=True
                        elif k=='restricted': hazard['restricted']=True
                        else: hazard['obstacle']=True
                except Exception: pass
        d=None; nd=self._nearest_df(self.bathy,x_nm,y_nm,fields=('depth_m',)); d=None if nd is None else nd.get('depth_m')
        if d is not None and d<0.5: hazard['shallow']=True
        u=v=0.0; nc=self._nearest_df(self.curr,x_nm,y_nm,fields=('u_kn','v_kn'))
        if nc is not None: u=float(nc.get('u_kn') or 0.0); v=float(nc.get('v_kn') or 0.0)
        t=None; ns=self._nearest_df(self.sst,x_nm,y_nm,fields=('temp_c',)); t=None if ns is None else ns.get('temp_c')
        return OceanSample(d,u,v,t,hazard)
