"""Nereus lib module: libs/navigation/colregs_zones.py. Auto-added docstring to improve coverage."""

import json, pathlib
from shapely.geometry import shape, Point
class ColregsZones:
    def __init__(self, path='data/ocean/colregs_zones.geojson'):
        self.path=pathlib.Path(path); self.zones=[]
        if self.path.exists():
            fc=json.loads(self.path.read_text(encoding='utf-8'))
            for f in fc.get('features',[]):
                self.zones.append((shape(f['geometry']), f.get('properties',{})))
    def rule_for(self, x:float, y:float)->str:
        p=Point(x,y)
        for geom,props in self.zones:
            if geom.contains(p): return props.get('rule','colregs')
        return 'colregs'
