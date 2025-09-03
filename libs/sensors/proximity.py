from __future__ import annotations

"""Nereus lib module: libs/sensors/proximity.py. Auto-added docstring to improve coverage."""

from typing import Dict, List
from libs.common.errors import HardwareNotAvailable, ConfigurationError

DIRS = [ 'N','NE','E','SE','S','SW','W','NW' ]

class ProximityRing:
    def __init__(self, backend: str|None=None, count: int = 8, **kwargs):
        self.backend = (backend or "").lower()
        if not self.backend:
            raise ConfigurationError("PROX_BACKEND requerido (vl53l1x|hcsr04)")
        self.count = max(4, min(8, count))
        self.kwargs = kwargs

    def read_all(self) -> Dict[str, float]:
        if self.backend == "vl53l1x":
            try:
                import vl53l1x  # type: ignore
            except Exception as e:
                raise HardwareNotAvailable(f"VL53L1X no disponible: {e}")
            # Se asume matriz de sensores con direcciones I2C definidas en kwargs/env
            addrs = self.kwargs.get("i2c_addrs") or []
            if not addrs:
                raise ConfigurationError("i2c_addrs requerido para VL53L1X (lista de hex)")
            dists=[]
            for a in addrs[:self.count]:
                try:
                    sensor = vl53l1x.VL53L1X(i2c_bus=int(self.kwargs.get("bus",1)), i2c_address=int(a,16))
                    sensor.open()
                    sensor.start_ranging(1)
                    d = sensor.get_distance()/1000.0  # mm -> m
                    sensor.stop_ranging(); sensor.close()
                    dists.append(float(d))
                except Exception as e:
                    raise HardwareNotAvailable(f"VL53L1X addr {a} fallo: {e}")
            return {d: dists[i] for i,d in enumerate(DIRS[:len(dists)])}
        if self.backend == "hcsr04":
            try:
                from gpiozero import DistanceSensor  # type: ignore
            except Exception as e:
                raise HardwareNotAvailable(f"HC-SR04 no disponible: {e}")
            pairs = self.kwargs.get("pins") or []
            if not pairs or len(pairs) < self.count:
                raise ConfigurationError("pins requerido para HC-SR04 (lista de {echo,trigger})")
            out={}
            for i, d in enumerate(DIRS[:self.count]):
                cfg = pairs[i]
                sensor = DistanceSensor(echo=cfg["echo"], trigger=cfg["trigger"])
                out[d] = float(sensor.distance)  # en metros
                sensor.close()
            return out
        raise ConfigurationError(f"Backend proximidad no soportado: {self.backend}")

    def min_distance(self) -> float:
        m = self.read_all()
        return float(min(m.values())) if m else 999.0
