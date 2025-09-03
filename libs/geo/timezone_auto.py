import os
from typing import Tuple
try:
    from timezonefinder import TimezoneFinder
    import pytz
except Exception:
    TimezoneFinder = None
    pytz = None

def tz_from_coords(lat: float, lon: float) -> Tuple[str, int]:
    """Return IANA tz name and UTC offset (minutes) for given coordinates."""
    if TimezoneFinder is None or pytz is None:
        raise RuntimeError("timezonefinder/pytz not installed")
    tf = TimezoneFinder()
    name = tf.timezone_at(lng=lon, lat=lat)
    if not name:
        raise RuntimeError("timezone not found")
    tz = pytz.timezone(name)
    from datetime import datetime
    now = datetime.utcnow()
    offset = int(tz.utcoffset(now).total_seconds()//60)
    return name, offset
