"""Nereus lib module: libs/maps/loader.py. Auto-added docstring to improve coverage."""
import json, os
from pathlib import Path
from typing import Dict, Any, List

class MapSources:
    def __init__(self, root: str, no_go_file: str, currents_file: str):
        self.root = Path(root)
        self.no_go_file = self.root / no_go_file
        self.currents_file = self.root / currents_file
        self.no_go_rects = []    # lista de rectángulos dict
        self.currents = []       # lista de zonas con {"min_lon","min_lat","max_lon","max_lat","speed_kn","dir_deg"}
        self.load()

    def load(self):
        self.no_go_rects = []
        self.currents = []
        if self.no_go_file.exists():
            try:
                self.no_go_rects = json.loads(self.no_go_file.read_text(encoding="utf-8"))
            except Exception:
                self.no_go_rects = []
        if self.currents_file.exists():
            try:
                self.currents = json.loads(self.currents_file.read_text(encoding="utf-8"))
            except Exception:
                self.currents = []

    def current_at(self, lon: float, lat: float):
        for z in self.currents:
            if z["min_lon"] <= lon <= z["max_lon"] and z["min_lat"] <= lat <= z["max_lat"]:
                return z
        return None
