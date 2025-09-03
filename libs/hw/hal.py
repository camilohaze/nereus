"""Nereus lib module: libs/hw/hal.py. Auto-added docstring to improve coverage."""

from dataclasses import dataclass
import json, pathlib
@dataclass
class Device: kind:str; id:str; ok:bool=True; meta:dict=None
class HAL:
    def __init__(self, cfg='data/configs/hw_default.json'):
        self.cfg_path=pathlib.Path(cfg); self.devices=[]
        if self.cfg_path.exists():
            cfg=json.loads(self.cfg_path.read_text(encoding='utf-8'))
            for c in cfg.get('components',[]):
                self.devices.append(Device(c['module'], c['id'], True, c.get('meta',{})))
    def find(self, kind:str): return [d for d in self.devices if d.kind==kind]
    def summary(self): 
        return {d.kind: len([x for x in self.devices if x.kind==d.kind]) for d in self.devices}
