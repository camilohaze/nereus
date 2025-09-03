from __future__ import annotations

import urllib.parse
"""Simple sensor client utilities.

This module provides helper functions for other services to retrieve
position and heading information from the underlying sensorsd or, as a
fallback, from environment variables.  The goal is to decouple
services such as the navigation stack and autopilot from direct
environment variable access and allow a single point of integration
when actual sensor data becomes available.

The ``subscribe_position`` coroutine yields the most recent position
and heading at a configurable interval.  Currently it reads from
``os.environ`` but can later be extended to pull from a shared
telemetry bus or file.

``get_position_sync`` provides a blocking alternative for synchronous
code paths.
"""


import os
import asyncio
from typing import Tuple, AsyncIterator

try:
    # Requests is used for optional HTTP fetching from sensorsd.  If not
    # available, the import will fail silently and remote fetching will
    # be skipped.
    import requests  # type: ignore
except Exception:
    requests = None  # type: ignore

def _read_env() -> Tuple[Tuple[float, float], float]:
    """Obtain the current position and heading from multiple sources.

    The order of precedence is:
      1. **Remote sensorsd HTTP API**: if the environment variable
         ``SENSORSD_URL`` is set and the ``requests`` library is available,
         perform a GET request to ``{SENSORSD_URL}/position``.  The
         expected JSON keys are ``lon``, ``lat`` and ``hdg``.
      2. **Local position file**: read ``data/runtime/position.json`` and
         extract ``lon``, ``lat`` and ``hdg``.
      3. **Environment variables**: ``LON``, ``LAT`` and ``HDG``.
      4. **Hardcoded defaults**: (−75.6, 6.24) for position and 0.0 for
         heading.

    Any parsing error or failed network call causes the function to
    fall through to the next source.
    """
    # 1. Try remote sensorsd HTTP endpoint
    base = os.getenv("SENSORSD_URL")
    if base and requests is not None:
        url = base.rstrip("/") + "/position"
        try:
            resp = requests.get(url, timeout=2)
            if resp.status_code == 200:
                data = resp.json()
                lon = float(data.get("lon", -75.6))
                lat = float(data.get("lat", 6.24))
                hdg = float(data.get("hdg", 0.0))
                return (lon, lat), hdg
        except Exception:
            pass  # fall back to other sources
    # 2. Local file
    from pathlib import Path
    p = Path("data/runtime/position.json")
    if p.exists():
        try:
            import json
            data = json.loads(p.read_text(encoding="utf-8"))
            lon = float(data.get("lon", -75.6))
            lat = float(data.get("lat", 6.24))
            hdg = float(data.get("hdg", 0.0))
            return (lon, lat), hdg
        except Exception:
            pass
    # 3. Environment variables
    try:
        lon = float(os.getenv("LON", "-75.6"))
        lat = float(os.getenv("LAT", "6.24"))
        hdg = float(os.getenv("HDG", "0.0"))
        return (lon, lat), hdg
    except Exception:
        # 4. Hardcoded defaults
        return (-75.6, 6.24), 0.0


async def subscribe_position(interval: float = 1.0) -> AsyncIterator[Tuple[Tuple[float, float], float]]:
    """Asynchronously yield the current position and heading at a fixed interval.

    This coroutine can be used by services to receive updates
    continuously without blocking the event loop.  It currently
    delegates to ``_read_env``; in future revisions it may call
    sensorsd over gRPC, WebSocket or another IPC mechanism.

    Args:
        interval: number of seconds to wait between updates.

    Yields:
        A tuple ``((lon, lat), heading_deg)`` with the current
        estimated position and heading.
    """
    while True:
        yield _read_env()
        await asyncio.sleep(interval)


def get_position_sync() -> Tuple[Tuple[float, float], float]:
    """Return the current position and heading synchronously.

    This function is safe to call from synchronous code and will
    immediately return the latest known values.  It uses the same
    underlying logic as ``subscribe_position``.
    """
    return _read_env()

# --- BEGIN: sensor-integration additions (v17.2.0) ---
import json as _json
from datetime import datetime as _dt, timezone as _tz
try:
    import websockets as _ws  # type: ignore
except Exception:
    _ws = None

try:
    from libs.sensors.schemas import SensorFix as _SensorFix  # type: ignore
except Exception:
    _SensorFix = None  # type: ignore

_SENSORSD_WS_URL = os.getenv("SENSORSD_WS_URL", "ws://localhost:8078/ws/position")
SENSORSD_TOKEN = os.getenv("SENSORSD_TOKEN", None)
_SENSOR_STALE_AFTER_MS = int(os.getenv("SENSOR_STALE_AFTER_MS", "3000"))

async def subscribe_fix(stale_after_ms: int = _SENSOR_STALE_AFTER_MS):
    backoff = 0.5
    while True:
        if _ws is None or _SensorFix is None:
            await asyncio.sleep(1.0)
            continue
        try:
            async with _ws.connect(_SENSORSD_WS_URL, ping_interval=20, ping_timeout=20) as conn:
                backoff = 0.5
                async for raw in conn:
                    try:
                        data = _json.loads(raw)
                        fix = _SensorFix(**data)
                        age_ms = (_dt.now(_tz.utc) - fix.ts).total_seconds() * 1000.0
                        if age_ms <= stale_after_ms:
                            yield fix
                    except Exception:
                        continue
        except Exception:
            await asyncio.sleep(backoff)
            backoff = min(backoff * 2.0, 5.0)

def get_position_sync():
    if _SensorFix is None:
        return None
    try:
        from pathlib import Path as _Path
        p = _Path("data/runtime/position.json")
        if not p.exists():
            return None
        d = _json.loads(p.read_text(encoding="utf-8"))
        return _SensorFix(**d)
    except Exception:
        return None
# --- END: sensor-integration additions (v17.2.0) ---
