"""Nereus lib module: libs/ml/rul_model.py. Auto-added docstring to improve coverage."""

import numpy as np, json, pathlib

def extract_features(acc):
    acc = np.asarray(acc, dtype=float)
    if acc.size==0: return {"rms":0,"kurtosis":0,"crest":0}
    rms = float(np.sqrt(np.mean(acc**2)))
    kurt = float(np.mean(((acc-np.mean(acc))/ (np.std(acc)+1e-9))**4))
    crest = float(np.max(np.abs(acc)) / (rms+1e-9))
    return {"rms":rms,"kurtosis":kurt,"crest":crest}

def estimate_rul(feat):
    # Heurística: alta kurtosis/crest -> degradación
    score = 1.0
    score -= min(0.6, 0.2*max(0, feat["kurtosis"]-3.0))
    score -= min(0.3, 0.1*max(0, feat["crest"]-3.0))
    score = max(0.0, min(1.0, score))
    days = 30*score  # días de vida remanente aproximados
    return {"health_score": score, "RUL_days": days}
