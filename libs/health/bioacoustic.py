"""Nereus lib module: libs/health/bioacoustic.py. Auto-added docstring to improve coverage."""
import numpy as np
from typing import Dict, Any

def analyze_audio(samples, fs_hz: float) -> Dict[str,Any]:
    x = np.asarray(samples, dtype=float)
    n = len(x)
    if n<256: return {"ok":False,"reason":"few_samples"}
    x = x - np.mean(x)
    X = np.fft.rfft(x*np.hanning(n))
    f = np.fft.rfftfreq(n, d=1.0/fs_hz)
    mag = np.abs(X)
    # Patrones simples: cavitación (3–8 kHz), goteo/fuga (800–1500 Hz tono estrecho)
    band_cav = (f>=3000)&(f<=8000)
    band_drip = (f>=800)&(f<=1500)
    cav = float(np.mean(mag[band_cav]))
    drip = float(np.max(mag[band_drip]) / (np.mean(mag[band_drip])+1e-9))
    flags = []
    if cav> (np.mean(mag)+3*np.std(mag)): flags.append("cavitacion_sospechosa")
    if drip>8.0: flags.append("posible_fuga_goteo")
    return {"ok":True,"cav":cav,"drip":drip,"flags":flags}
