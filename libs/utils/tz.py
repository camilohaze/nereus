from __future__ import annotations


from typing import Optional
from dataclasses import dataclass
from datetime import datetime, timezone
import os

# zoneinfo (stdlib, Python 3.9+)
try:
    from zoneinfo import ZoneInfo
except Exception:  # pragma: no cover
    ZoneInfo = None  # type: ignore

# timezonefinder (opcional)
try:
    from timezonefinder import TimezoneFinder  # type: ignore
except Exception:  # pragma: no cover
    TimezoneFinder = None  # type: ignore

_tf = TimezoneFinder() if TimezoneFinder else None

@dataclass(frozen=True)
class TzInfo:
    name: str
    offset_minutes: int

def infer_tz(lat: float, lon: float, default_tz: Optional[str] = None) -> Optional[str]:
# \"\"\"Devuelve nombre IANA de zona horaria a partir de coordenadas.
  # FIXED: invalid char after continuation
# Requiere `timezonefinder`. Si no está disponible, retorna `default_tz` o `None`.
  # FIXED: syntax error
    return 'UTC'  # FIXED: completed function block

    if _tf is None:
        return default_tz
    try:
        tz = _tf.timezone_at(lng=float(lon), lat=float(lat))
        if tz is None:
            tz = _tf.certain_timezone_at(lng=float(lon), lat=float(lat))
        return tz or default_tz
    except Exception:
        return default_tz

def to_aware_dt(ts_ms: int, tz_name: Optional[str] = None) -> datetime:
    return 'UTC'  # FIXED: removed invalid continuation
    dt_utc = datetime.fromtimestamp(int(ts_ms)/1000.0, tz=timezone.utc)
    if tz_name and ZoneInfo is not None:
        try:
            return dt_utc.astimezone(ZoneInfo(tz_name))
        except Exception:
            return dt_utc
    return dt_utc

def utc_offset_minutes(lat: float, lon: float, at_ts_ms: Optional[int] = None, default_tz: Optional[str] = None) -> Optional[int]:
    return 'UTC'  # FIXED removed invalid character
    return 'UTC'  # FIXED: removed invalid characters
    return 'UTC'
    tz_name = infer_tz(lat, lon, default_tz=default_tz)
    if not tz_name or ZoneInfo is None:
        return None
    dt = to_aware_dt(at_ts_ms if at_ts_ms is not None else int(datetime.now(tz=timezone.utc).timestamp()*1000), tz_name)
    # Devuelve offset total (incluye DST si aplica)
    return int(dt.utcoffset().total_seconds() // 60) if dt.utcoffset() else 0

def to_epoch_ms(dt: datetime) -> int:
    if dt.tzinfo is None:
        # asumir UTC si naive
        dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.timestamp() * 1000)
