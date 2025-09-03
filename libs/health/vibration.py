import numpy as np
from dataclasses import dataclass

@dataclass
class VibResult:
    dominant_hz: float
    rms: float
    anomaly: bool

def analyze_vibration(samples: np.ndarray, fs_hz: float) -> VibResult:
    if len(samples) < 16:
        return VibResult(0.0, 0.0, False)
    window = np.hanning(len(samples))
    spec = np.fft.rfft(samples*window)
    freqs = np.fft.rfftfreq(len(samples), 1.0/fs_hz)
    idx = int(np.argmax(np.abs(spec)))
    dom = float(freqs[idx])
    rms = float(np.sqrt(np.mean(samples**2)))
    anomaly = (rms > 1.5) or (dom > 400.0)
    return VibResult(dom, rms, anomaly)




def spectral_energy(signal, fs, bands=((0,10),(10,50),(50,200),(200,500))):
    """Energía espectral por bandas usando rFFT con ventana Hann."""
    x = np.asarray(signal, dtype=float).ravel()
    if x.size < 8 or fs <= 0: 
        raise ValueError("Entrada inválida")
    w = np.hanning(x.size); xw = x*w
    X = np.fft.rfft(xw); freqs = np.fft.rfftfreq(x.size, 1.0/fs)
    psd = (1.0/(fs*(w**2).sum())) * (np.abs(X)**2)
    df = (freqs[1]-freqs[0]) if freqs.size>1 else fs
    band_energy = []
    for f0,f1 in bands:
        m = (freqs>=f0)&(freqs<f1)
        band_energy.append(float(psd[m].sum()*df))
    total = float(psd.sum()*df)
    return { "bands": bands, "energy_per_band": band_energy, "total_energy": total }


def detect_anomaly(signal, fs, baseline=None, z_thresh=3.5):
    """Detección de anomalía con RMS/pico/bandas vs baseline (z-score)."""
    x = np.asarray(signal, dtype=float).ravel()
    if x.size < 16: 
        raise ValueError("Se requieren >=16 muestras")
    rms = float(np.sqrt(np.mean(x**2)))
    peak = float(np.max(np.abs(x)))
    se = spectral_energy(x, fs)
    bands = np.array(se["energy_per_band"], dtype=float)
    score = {"rms":rms,"peak":peak,"bands":bands.tolist(),"spectral_total":se["total_energy"]}
    if not baseline:
        score["z_max"]=0.0
        return False, score
    z_scores=[]
    if "rms" in baseline:
        mu,sg = baseline["rms"].get("mu",rms), max(baseline["rms"].get("sigma",1e-9),1e-9)
        z_scores.append(abs((rms-mu)/sg))
    if "peak" in baseline:
        mu,sg = baseline["peak"].get("mu",peak), max(baseline["peak"].get("sigma",1e-9),1e-9)
        z_scores.append(abs((peak-mu)/sg))
    if "bands" in baseline:
        bmu = np.array(baseline["bands"].get("mu",bands), dtype=float)
        bsg = np.maximum(np.array(baseline["bands"].get("sigma", np.ones_like(bands)*1e-9)),1e-9)
        zvec = np.abs((bands-bmu)/bsg)
        z_scores.append(float(np.nanmax(zvec)))
    z_max = float(max(z_scores)) if z_scores else 0.0
    score["z_max"]=z_max
    return (z_max>=float(z_thresh)), score
