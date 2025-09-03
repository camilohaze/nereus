
import math

def bandpower(samples:list[float], fs:float, f1:float, f2:float)->float:
    N=len(samples)
    if N<16: return 0.0
    acc=0.0
    for k in range(int(f1), min(int(f2), int(fs/2))):
        s=0.0
        for n,x in enumerate(samples):
            s += x * math.cos(2*math.pi*k*n/N)
        acc += (s/N)**2
    return acc

def detect_cavitation_or_leak(samples:list[float], fs:float)->dict:
    """Heurística: cavitación ~ alta energía banda 2-8 kHz; fuga goteo ~ 200-600 Hz impulsivo."""
    cav = bandpower(samples, fs, 2000, 8000)
    leak = bandpower(samples, fs, 200, 600)
    total = cav + leak + 1e-9
    cav_score = cav/total; leak_score = leak/total
    label = "normal"
    if cav_score>0.65: label="cavitation"
    elif leak_score>0.55: label="leak"
    return {"label": label, "cav_score": cav_score, "leak_score": leak_score}
