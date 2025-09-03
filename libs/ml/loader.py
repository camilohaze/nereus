import os, pickle
from pathlib import Path

def _models_dir() -> Path:
    # models/ en la raíz del repo
    here = Path(__file__).resolve()
    return (here.parent.parent.parent / "models").resolve()

def load_model(name: str):
    mdl_dir = _models_dir()
    path = mdl_dir / f"{name}.pkl"
    if not path.exists():
        raise FileNotFoundError(f"Model not found: {path}")
    with open(path, "rb") as f:
        return pickle.load(f)
