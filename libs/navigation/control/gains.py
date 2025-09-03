from __future__ import annotations

"""Nereus lib module: libs/navigation/control/gains.py. Auto-added docstring to improve coverage."""

from dataclasses import dataclass
import yaml, pathlib, json, time

# Use the shared state_store to persist the navigation profile
try:
    from libs import state_store  # type: ignore
except Exception:
    state_store = None  # type: ignore
from libs.environment.sea_state import rough as sea_rough

CFG = pathlib.Path("data/configs/nav_profiles.yaml")
STATE = pathlib.Path("data/runtime/nav_profile_state.json")
OVR  = pathlib.Path("data/runtime/heading_override.json")  # mag_enabled
LOCK = pathlib.Path("data/runtime/nav_profile_lock.json")  # lock temporal por debounce

@dataclass

@dataclass
class Gains:
    yaw_kp: float
    yaw_ki: float
    yaw_kd: float
    cog_weight: float
    gyro_weight: float
    # nuevos
    yaw_rate_limit_dps: float
    heading_step_limit_deg: float

    yaw_kp: float
    yaw_ki: float
    yaw_kd: float
    cog_weight: float
    gyro_weight: float

def _load_profiles():
    y = yaml.safe_load(CFG.read_text(encoding="utf-8")) if CFG.exists() else {}
    return (y.get("profiles") or {}), (y.get("active") or "auto")

def _save_state(active: str, effective: str) -> None:
    """Persist the current nav profile state.

    This function delegates to ``libs.state_store.save_json`` when
    available to leverage atomic writes and timestamp injection.  If
    the shared module cannot be imported, it falls back to writing
    the JSON directly.
    """
    data = {"active": active, "effective": effective}
    if state_store is not None:
        try:
            state_store.save_json(STATE, data)
            return
        except Exception:
            # Fall through to legacy write if saving fails
            pass
    # Legacy behaviour
    STATE.parent.mkdir(parents=True, exist_ok=True)
    data["ts"] = time.time()
    STATE.write_text(json.dumps(data, indent=2), encoding="utf-8")

def _load_state() -> dict:
    """Load the persisted nav profile state.

    Attempts to use ``libs.state_store.load_json`` if available.  If
    the state file is missing or cannot be parsed, returns a default
    state with ``active`` set to ``auto`` and ``effective`` set to
    ``normal``.
    """
    if state_store is not None:
        try:
            data = state_store.load_json(STATE)
            if isinstance(data, dict) and data:
                return data
        except Exception:
            pass
    if STATE.exists():
        try:
            return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"active": "auto", "effective": "normal"}

def _mag_enabled():
    if OVR.exists():
        try:
            j = json.loads(OVR.read_text(encoding="utf-8"))
            return bool(j.get("mag_enabled", True))
        except Exception:
            return True
    return True

def resolve_profile()->tuple[str, Gains, str]:
    profiles, active = _load_profiles()
    effective = active
    reason = 'manual'
    # lock temporal tiene prioridad si está activo
    locked, lobj = _lock_active()
    if active == "auto":
        if locked:
            effective = "mag_degraded"; reason = 'lock_debounce'
        else:
            # SWH con histéresis
            try:
                rough, rreason = sea_rough()
            except Exception:
                rough, rreason = (False, 'swh_error')
            if rough:
                effective = "storm_safe"; reason = 'auto_sea_rough'
            else:
                if _mag_enabled():
                    effective = "normal"; reason = 'auto_sea_calm'
                else:
                    effective = "mag_degraded"; reason = 'auto_mag_degraded'
    p = profiles.get(effective) or profiles.get("normal") or {}
    g = Gains(
        yaw_kp=float(p.get("yaw_kp", 1.0)),
        yaw_ki=float(p.get("yaw_ki", 0.1)),
        yaw_kd=float(p.get("yaw_kd", 0.05)),
        cog_weight=float(p.get("cog_weight", 0.3)),
        gyro_weight=float(p.get("gyro_weight", 0.2)),
        yaw_rate_limit_dps=float(p.get("yaw_rate_limit_dps", 15.0)),
        heading_step_limit_deg=float(p.get("heading_step_limit_deg", 6.0)),
    )
    _save_state(active, effective)
    return effective, g, reason

def set_active_profile(name: str):
    y = yaml.safe_load(CFG.read_text(encoding="utf-8")) if CFG.exists() else {}
    if name != "auto" and name not in (y.get("profiles") or {}):
        raise ValueError(f"perfil '{name}' no existe")
    y["active"] = name
    CFG.parent.mkdir(parents=True, exist_ok=True)
    CFG.write_text(yaml.safe_dump(y, sort_keys=False), encoding="utf-8")
    eff,_ = resolve_profile()
    return eff


def _lock_active():
    if LOCK.exists():
        try:
            j = json.loads(LOCK.read_text(encoding='utf-8'))
            until = float(j.get('until_ts', 0))
            return time.time() < until, j
        except Exception:
            return False, None
    return False, None
