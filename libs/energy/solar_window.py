from __future__ import annotations

"""Nereus lib module: libs/energy/solar_window.py. Auto-added docstring to improve coverage."""

from dataclasses import dataclass
from typing import Optional, Dict, Any
import datetime as dt

try:
    from timezonefinder import TimezoneFinder  # type: ignore
    _TF = TimezoneFinder()
except Exception:
    _TF = None

try:
    from astral import LocationInfo  # type: ignore
    from astral.sun import sun       # type: ignore
    _HAVE_ASTRAL = True
except Exception:
    _HAVE_ASTRAL = False

@dataclass
class SolarWindow:
    tz: str
    sunrise: str   # ISO local
    sunset: str    # ISO local
    solar_noon: str
    day_length_h: float
    civil_twilight_start: str
    civil_twilight_end: str

def guess_tz(lat: float, lon: float, fallback: str="UTC")->str:
    if _TF is None:
        return fallback
    try:
        tz = _TF.timezone_at(lat=lat, lng=lon)
        return tz or fallback
    except Exception:
        return fallback

def compute_window(lat: float, lon: float, when: Optional[dt.date]=None, tz_hint: Optional[str]=None)->Optional[SolarWindow]:
    if not _HAVE_ASTRAL:
        return None
    tzname = tz_hint or guess_tz(lat, lon, "UTC")
    loc = LocationInfo(name="Nereus", region="", timezone=tzname, latitude=lat, longitude=lon)
    d = when or dt.date.today()
    s = sun(loc.observer, date=d, tzinfo=loc.timezone)
    # construir objeto
    def iso_local(x): return x.isoformat()
    dl = (s["sunset"] - s["sunrise"]).total_seconds()/3600.0
    return SolarWindow(
        tz=tzname,
        sunrise=iso_local(s["sunrise"]),
        sunset=iso_local(s["sunset"]),
        solar_noon=iso_local(s["noon"]),
        day_length_h=round(dl, 2),
        civil_twilight_start=iso_local(s["dawn"]),
        civil_twilight_end=iso_local(s["dusk"]),
    )

def is_night(now_utc: Optional[dt.datetime], window: SolarWindow)->bool:
    # Asumimos las cadenas en ISO local del mismo día
    import dateutil.parser, pytz  # type: ignore
    tz = pytz.timezone(window.tz)
    now_local = (now_utc or dt.datetime.utcnow().replace(tzinfo=dt.timezone.utc)).astimezone(tz)
    sr = dateutil.parser.isoparse(window.sunrise).astimezone(tz)
    ss = dateutil.parser.isoparse(window.sunset).astimezone(tz)
    return not (sr <= now_local <= ss)
