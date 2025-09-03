from __future__ import annotations

"""Experimental evaluation wrapper."""
from libs.ml.eval.evaluate import evaluate

def run_eval(model_path: str, X, y):
    return evaluate(model_path, X, y)
