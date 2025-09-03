"""Nereus lib module: libs/vision/adaptive_rate.py. Auto-added docstring to improve coverage."""
import yaml
from pathlib import Path

def compute_rate(default_fps: int = 10, budget_file: str = "data/configs/energy_budget.yml") -> int:
    p = Path(budget_file)
    if not p.exists():
        return default_fps
    cfg = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    budget = float(cfg.get("vision_fps_budget", default_fps))
    budget = max(1.0, min(30.0, budget))
    return int(budget)
