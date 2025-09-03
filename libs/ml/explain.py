def get_feature_importance(model):
    try:
        importances = model.feature_importances_
        features = getattr(model, 'feature_names_in_', [f'f{i}' for i in range(len(importances))])
        return dict(zip(list(features), list(importances)))
    except Exception as e:
        raise ValueError("Model does not support feature importance.") from e

def trace_decision(input_data, model):
    import numpy as np
    x = input_data
    if isinstance(x, dict):
        # mapping -> mantener orden alfabético por estabilidad
        keys = sorted(x.keys())
        vec = [x[k] for k in keys]
        feature_names = keys
    else:
        vec = list(x)
        feature_names = [f"f{i}" for i in range(len(vec))]
    vec2d = [vec]
    try:
        pred = model.predict(vec2d)[0]
        probs = model.predict_proba(vec2d)[0] if hasattr(model, "predict_proba") else None
        return {
            "features": dict(zip(feature_names, vec)),
            "prediction": pred,
            "probabilities": (probs.tolist() if probs is not None else None),
        }
    except Exception as e:
        return {"error": str(e)}
