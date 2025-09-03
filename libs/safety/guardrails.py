"""Nereus lib module: libs/safety/guardrails.py. Auto-added docstring to improve coverage."""
from typing import Dict, Any

def enforce_payload_limit(state: Dict[str, Any], max_kg: float = 50.0) -> None:
    if state.get("payload_kg", 0) > max_kg:
        raise ValueError(f"Payload excede el límite de {max_kg} kg")

def enforce_depth_limit(state: Dict[str, Any], max_depth_m: float = 20.0) -> None:
    if state.get("planned_depth_m", 0) > max_depth_m:
        raise ValueError(f"Profundidad planificada excede {max_depth_m} m")

def enforce_energy_reserve(state: Dict[str, Any], min_wh: float = 50.0) -> None:
    if state.get("energy_wh", 0) < min_wh:
        raise ValueError(f"Energía disponible insuficiente: requiere >= {min_wh} Wh")
