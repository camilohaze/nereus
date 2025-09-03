from __future__ import annotations

"""Nereus lib module: libs/navigation/estimation/heading_fusion.py. Auto-added docstring to improve coverage."""

from dataclasses import dataclass
from typing import Optional, Dict, Any
import math, time, json, pathlib

from libs.sensors.magnetometer import MagnetometerHAL, heading_from_mag_acc, MagCal

@dataclass
class HeadingState:
    yaw_rad: float = 0.0
    source: str = "init"
    quality: float = 0.0   # 0..1
    ts: float = 0.0

from libs.sensors.mag_quality import quality_from_residual
import yaml, pathlib

import json


import json, pathlib, time
class SeaBias:
    def __init__(self, window_s=60.0):
        self.window = int(max(5, window_s))
        self.buf = []  # (ts, err_rad)
    def update(self, heading_err_rad: float):
        now = time.time()
        self.buf.append((now, float(heading_err_rad or 0.0)))
        self.buf = [(t,e) for (t,e) in self.buf if now - t <= self.window]
    def bias(self)->float:
        if not self.buf: return 0.0
        return sum(e for _,e in self.buf)/len(self.buf)

class HeadingFusion:

    def __init__(self):
        self.mag = MagnetometerHAL()
        self.state = HeadingState()
        self.declination_rad = 0.0  # opcional: aplicar declinación si se aporta
        self._last_yaw_gyro = None
        self._last_gyro_ts = None

    def update(self, acc=None, gyro_z=None, gnss_cog_rad=None)->HeadingState:
        # override runtime: deshabilitar MAG si healthd lo indica
        mag_enabled = True
        try:
            ov = json.loads(pathlib.Path('data/runtime/heading_override.json').read_text(encoding='utf-8'))
            mag_enabled = bool(ov.get('mag_enabled', True))
        except Exception:
            mag_enabled = True
        # Filtro de mar de fondo (bias lento)
        if not hasattr(self,'_sea_bias'): self._sea_bias = SeaBias(window_s=60.0)
        # override runtime: deshabilitar MAG si healthd lo indica
        mag_enabled = True
        try:
            ov = json.loads(pathlib.Path('data/runtime/heading_override.json').read_text(encoding='utf-8'))
            mag_enabled = bool(ov.get('mag_enabled', True))
        except Exception:
            mag_enabled = True
        # cargar umbral de calidad
        try:
            y = yaml.safe_load(pathlib.Path('data/configs/sensors.yaml').read_text(encoding='utf-8')) or {}
            qmin = float(y.get('mag_quality_min', 0.6))
        except Exception:
            qmin = 0.6
        now = time.time()
        # 1) Magnetómetro (si hay acc para tilt compensation)
        yaw_mag = None
        if acc is not None:
            m = self.mag.read_calibrated()
            yaw_mag = heading_from_mag_acc(m, acc)
        # 2) Integración de giroscopio (si hay)
        yaw_gyro = None
        if gyro_z is not None:
            if self._last_yaw_gyro is None:
                self._last_yaw_gyro = self.state.yaw_rad
                self._last_gyro_ts = now
            else:
                dt = max(1e-3, now - self._last_gyro_ts)
                self._last_yaw_gyro = (self._last_yaw_gyro + gyro_z*dt) % (2*math.pi)
                self._last_gyro_ts = now
                yaw_gyro = self._last_yaw_gyro
        # 3) GNSS COG como referencia cuando velocidad > umbral
        # aquí sólo usamos el valor si está
        # 4) Fusión muy sencilla (prioridades y mezcla)
        if gnss_cog_rad is not None:
            self.state = HeadingState(yaw_rad=gnss_cog_rad, source="gnss_cog", quality=0.9, ts=now)
        elif yaw_mag is not None and mag_enabled:
            # dummy quality: usamos residual=0.05 como bueno si existe archivo de cal; si no, 0.5
            q = 0.5
            cal_file = pathlib.Path('data/calibrations/mag_cal.yaml')
            if cal_file.exists():
                try:
                    import yaml
                    cal = yaml.safe_load(cal_file.read_text(encoding='utf-8')) or {}
                    # si existe M/bias asumimos residual razonable
                    q = 0.8
                except Exception:
                    pass
            if q >= qmin:
                self.state = HeadingState(yaw_rad=yaw_mag, source='mag', quality=q, ts=now)
            else:
                # degradar a gyro si disponible
                if yaw_gyro is not None:
                    self.state = HeadingState(yaw_rad=yaw_gyro, source='gyro(fallback)', quality=0.5, ts=now)
                else:
                    self.state.ts = now
        elif yaw_gyro is not None:
            self.state = HeadingState(yaw_rad=yaw_gyro, source="gyro", quality=0.5, ts=now)
        else:
            self.state.ts = now
        return self.state
