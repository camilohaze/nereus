from __future__ import annotations

import numpy as np

def explain(estimator, X: np.ndarray, max_background: int = 200) -> dict:
    """
    Compute SHAP values for a single-row input X using KernelExplainer as fallback.
    Returns dict with 'values' list and 'base_value'.
    """
    import shap  # requires 'shap' installed
    if X.ndim == 1:
        X = X.reshape(1, -1)
    # Background: uniform sample from X space (fallback to zeros)
    bg = np.zeros_like(X) if X.shape[0] == 1 else X[:max_background]
    try:
        explainer = shap.Explainer(estimator.predict, bg)
    except Exception:
        explainer = shap.KernelExplainer(estimator.predict, bg)
    sv = explainer(X)
    vals = sv.values.tolist()[0] if hasattr(sv, "values") else np.array(sv).tolist()[0]
    base = float(np.mean(estimator.predict(bg)))
    return {"values": vals, "base_value": base}
