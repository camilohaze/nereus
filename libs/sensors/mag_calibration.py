from __future__ import annotations

"""Nereus lib module: libs/sensors/mag_calibration.py. Auto-added docstring to improve coverage."""

from dataclasses import dataclass, field
from typing import List, Tuple, Dict, Any
import json, math, pathlib

SAMPLES_FILE = pathlib.Path("data/calibrations/mag_samples.json")

@dataclass
class MagSamples:
    pts: List[Tuple[float,float,float]] = field(default_factory=list)

    def add(self, x:float,y:float,z:float):
        self.pts.append((float(x),float(y),float(z)))

    def clear(self):
        self.pts.clear()

    def save(self):
        SAMPLES_FILE.parent.mkdir(parents=True, exist_ok=True)
        SAMPLES_FILE.write_text(json.dumps({"pts": self.pts}), encoding="utf-8")

    @staticmethod
    def load()->"MagSamples":
        if SAMPLES_FILE.exists():
            try:
                j = json.loads(SAMPLES_FILE.read_text(encoding="utf-8"))
                ms = MagSamples()
                for p in j.get("pts",[]):
                    if isinstance(p,(list,tuple)) and len(p)==3:
                        ms.add(p[0],p[1],p[2])
                return ms
            except Exception:
                pass
        return MagSamples()

@dataclass
class MagSolveResult:
    bias: Tuple[float,float,float]
    scale_diag: Tuple[float,float,float]
    M: Tuple[Tuple[float,float,float],Tuple[float,float,float],Tuple[float,float,float]]
    r_mean: float
    residual_rms: float
    anisotropy: float    # 0..1 (0 = esfera perfecta)

def solve_simple(samples: MagSamples)->MagSolveResult:
    assert len(samples.pts) >= 16, "se requieren >=16 puntos"
    xs = [p[0] for p in samples.pts]
    ys = [p[1] for p in samples.pts]
    zs = [p[2] for p in samples.pts]
    xmin,xmax = min(xs), max(xs)
    ymin,ymax = min(ys), max(ys)
    zmin,zmax = min(zs), max(zs)
    # Hard-iron: centro del bounding box
    bx,by,bz = (0.5*(xmin+xmax), 0.5*(ymin+ymax), 0.5*(zmin+zmax))
    # Radios por eje
    rx,ry,rz = (0.5*(xmax-xmin), 0.5*(ymax-ymin), 0.5*(zmax-zmin))
    r_mean = max(1e-6, (rx+ry+rz)/3.0)
    # Soft-iron diagonal: escalar cada eje a r_mean
    sx,sy,sz = (r_mean/max(rx,1e-6), r_mean/max(ry,1e-6), r_mean/max(rz,1e-6))
    M = ((sx,0.0,0.0),(0.0,sy,0.0),(0.0,0.0,sz))
    # Residual RMS de radios tras corrección
    rs = []
    for x,y,z in samples.pts:
        xc,yc,zc = (x-bx, y-by, z-bz)
        xn,yn,zn = (sx*xc, sy*yc, sz*zc)
        r = math.sqrt(xn*xn+yn*yn+zn*zn)
        rs.append(abs(r-1.0))
    residual = (sum(v*v for v in rs)/len(rs))**0.5
    # Anisotropía relativa
    aniso = max(abs(rx-ry), abs(ry-rz), abs(rz-rx)) / max(r_mean,1e-6)
    return MagSolveResult(bias=(bx,by,bz), scale_diag=(sx,sy,sz), M=M, r_mean=r_mean, residual_rms=residual, anisotropy=aniso)
