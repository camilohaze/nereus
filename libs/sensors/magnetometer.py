from __future__ import annotations


from dataclasses import dataclass
from typing import Optional, Tuple, Dict, Any
import math, json, pathlib, time

CALIB_FILE = pathlib.Path("data/calibrations/mag_cal.yaml")

@dataclass
class MagCal:
    bias: Tuple[float,float,float] = (0.0,0.0,0.0)    # hard-iron
    M: Tuple[Tuple[float,float,float], Tuple[float,float,float], Tuple[float,float,float]] = ((1,0,0),(0,1,0),(0,0,1))  # soft-iron 3x3

    @staticmethod
    def load()->"MagCal":
        try:
            import yaml
            d = yaml.safe_load(CALIB_FILE.read_text(encoding="utf-8"))
            b = tuple(float(x) for x in d.get("bias",[0,0,0]))
            M = d.get("M") or [[1,0,0],[0,1,0],[0,0,1]]
            M = (tuple(float(x) for x in M[0]), tuple(float(x) for x in M[1]), tuple(float(x) for x in M[2]))
            return MagCal(bias=b, M=M)
        except Exception:
            return MagCal()

    def save(self):
        import yaml
        CALIB_FILE.parent.mkdir(parents=True, exist_ok=True)
        yaml.safe_dump({"bias": list(self.bias), "M": [list(self.M[0]), list(self.M[1]), list(self.M[2])]}, CALIB_FILE.open("w", encoding="utf-8"))

def _mat_vec(M, v):
    return (
        M[0][0]*v[0] + M[0][1]*v[1] + M[0][2]*v[2],
        M[1][0]*v[0] + M[1][1]*v[1] + M[1][2]*v[2],
        M[2][0]*v[0] + M[2][1]*v[1] + M[2][2]*v[2],
    )

class MagnetometerHAL:
    """HAL genérico. Implementa:
      - fuente primaria: IMU con mag 3D accesible vía /dev/tty* (NMEA HDG/HDT) o I2C (no implementado directo).
      - fuente secundaria: archivo/pipe `logs/mag_raw.ndjson` (para pruebas).
    """
    def __init__(self):
        self._last = None
        self.cal = MagCal.load()

    def read_raw(self)->Optional[Tuple[float,float,float]]:
        # Intenta NMEA HDM/HDG/HDT en `logs/imu_nmea.ndjson` (última línea)
        import pathlib, json
        p = pathlib.Path("logs/imu_nmea.ndjson")
        if p.exists():
            try:
                ln = p.read_text(encoding="utf-8").strip().splitlines()[-1]
                j = json.loads(ln)
                if "mag" in j:  # {'mag': {'mx':..,'my':..,'mz':..}}
                    r = (float(j["mag"]["mx"]), float(j["mag"]["my"]), float(j["mag"]["mz"]))
                    self._last = r; return r
            except Exception:
                pass
        # fallback: mag_raw.ndjson
        p = pathlib.Path("logs/mag_raw.ndjson")
        if p.exists():
            try:
                ln = p.read_text(encoding="utf-8").strip().splitlines()[-1]
                j = json.loads(ln)
                r = (float(j["mx"]), float(j["my"]), float(j["mz"]))
                self._last = r; return r
            except Exception:
                pass
        return self._last

    def read_calibrated(self)->Optional[Tuple[float,float,float]]:
        r = self.read_raw()
        if r is None: return None
        # hard-iron
        bx,by,bz = self.cal.bias
        v = (r[0]-bx, r[1]-by, r[2]-bz)
        # soft-iron
        v2 = _mat_vec(self.cal.M, v)
        return v2

def heading_from_mag_acc(mag_xyz, acc_xyz)->Optional[float]:
    """Devuelve heading (rad, 0=Norte, +Este) con compensación de tilt usando acelerómetro.
    mag_xyz y acc_xyz son tuplas (x,y,z) en cuerpo.
    """
    if mag_xyz is None or acc_xyz is None: return None
    mx,my,mz = mag_xyz; ax,ay,az = acc_xyz
    # Normalizar
    norm_a = math.sqrt(ax*ax + ay*ay + az*az) or 1.0
    ax,ay,az = ax/norm_a, ay/norm_a, az/norm_a
    # Pitch/roll aproximados
    pitch = math.atan2(-ax, math.sqrt(ay*ay + az*az))
    roll  = math.atan2(ay, az)
    # Rotar mag a plano horizontal (NED)
    mxh = mx*math.cos(pitch) + mz*math.sin(pitch)
    myh = mx*math.sin(roll)*math.sin(pitch) + my*math.cos(roll) - mz*math.sin(roll)*math.cos(pitch)
    # Heading
    hdg = math.atan2(-myh, mxh)  # 0=Norte, +Este
    if hdg < 0: hdg += 2*math.pi
    return hdg
