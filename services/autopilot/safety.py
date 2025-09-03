import os, asyncio, json
from datetime import datetime, timezone
try:
    from libs.config.client import get_config  # type: ignore
except Exception:
    get_config = None  # type: ignore

def _cfg_stale_ms():
    # precedence: config -> ENV -> default
    try:
        if get_config:
            c = get_config() or {}
            # try several plausible keys
            for k in ("sensor", "sensors", "telemetry", "navigation"):
                v = c.get(k, {}) if isinstance(c.get(k, {}), dict) else {}
                if "stale_after_ms" in v:
                    return int(v.get("stale_after_ms"))
            # flat key
            if "stale_after_ms" in c:
                return int(c["stale_after_ms"])
    except Exception:
        pass
    try:
        return int(os.getenv("SENSOR_STALE_AFTER_MS", "3000"))
    except Exception:
        return 3000

from typing import Optional
try:
    from libs.sensors.client import subscribe_fix, get_position_sync
except Exception:
    # fallback stubs
    async def subscribe_fix(*a, **k):
        while True:
            await asyncio.sleep(1.0)
    def get_position_sync():
        return None

STALE_AFTER_MS = _cfg_stale_ms()
_state = {"age_ms": 1e9, "ts": None}

def _utcnow():
    return datetime.now(timezone.utc)

async def background_watchdog():
    # prefer stream; if not available, periodically poll sync position
    # update _state['age_ms']
    async def _stream():
        async for fix in subscribe_fix():
            try:
                age_ms = (_utcnow() - fix.ts).total_seconds() * 1000.0
            except Exception:
                age_ms = 0.0
            _state["age_ms"] = age_ms
            _state["ts"] = getattr(fix, "ts", None)
    async def _poll():
        while True:
            pos = get_position_sync()
            if pos is not None:
                try:
                    age_ms = (_utcnow() - pos.ts).total_seconds() * 1000.0
                except Exception:
                    age_ms = 0.0
                _state["age_ms"] = age_ms
                _state["ts"] = getattr(pos, "ts", None)
            await asyncio.sleep(1.0)
    # run both; whichever yields updates
    await asyncio.gather(_stream(), _poll())

def is_stale() -> bool:
    return _state["age_ms"] > STALE_AFTER_MS

def apply_safety(rudder: float, throttle: float):
    if is_stale():
        return 0.0, 0.0
    return rudder, throttle


def apply_safety_map(controls: dict) -> dict:
    """
    Clamp a set of actuators if data is stale. Known keys include:
    rudder, throttle, left_thruster, right_thruster, bow_thruster, stern_thruster,
    elevator, aileron, prop, rpm, speed_cmd.
    """
    if is_stale():
        out = {}
        for k, v in controls.items():
            if isinstance(v, (int, float)):
                out[k] = 0.0
            else:
                out[k] = v
        return out
    return controls
