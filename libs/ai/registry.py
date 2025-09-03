from __future__ import annotations

from typing import Optional, Dict, Any
from dataclasses import dataclass, asdict
from pathlib import Path
import json, time, os, shutil, joblib

@dataclass
class ModelCard:
    name: str
    version: str
    task: str
    created_ts: int
    metrics: Dict[str, float]
    features: Dict[str, Any]

class ModelRegistry:
    def __init__(self, base_dir: str):
        self.base = Path(base_dir).resolve()
        self.base.mkdir(parents=True, exist_ok=True)

    def path_for(self, name: str, version: str) -> Path:
        p = (self.base / name / version)
        p.mkdir(parents=True, exist_ok=True)
        return p

    def write(self, name: str, version: str, model, card: ModelCard) -> Path:
        p = self.path_for(name, version)
        joblib.dump(model, p/"model.pkl")
        with open(p/"card.json","w",encoding="utf-8") as f:
            json.dump(asdict(card), f, ensure_ascii=False, indent=2)
        with open(self.base / name / "current.txt","w",encoding="utf-8") as f:
            f.write(version)
        return p

    def current_version(self, name: str) -> Optional[str]:
        f = self.base / name / "current.txt"
        if f.exists():
            return f.read_text(encoding="utf-8").strip()
        # fallback: última por mtime
        d = self.base / name
        if not d.exists():
            return None
        vers = sorted([p.name for p in d.iterdir() if p.is_dir()], reverse=True)
        return vers[0] if vers else None

    def load(self, name: str, version: Optional[str] = None):
        v = version or self.current_version(name)
        if not v:
            raise FileNotFoundError("no model version available")
        p = self.base / name / v / "model.pkl"
        if not p.exists():
            raise FileNotFoundError(f"model file not found: {p}")
        import joblib
        return joblib.load(p), v
