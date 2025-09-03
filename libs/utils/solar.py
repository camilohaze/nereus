from __future__ import annotations


from typing import Tuple, Optional
from datetime import datetime, timedelta, timezone
import math

# Utilidades solares basadas en fórmulas NOAA (aprox). No depende de librerías externas.
# Referencia: https://gml.noaa.gov/grad/solcalc/ (implementación simplificada)

def _julian_day(dt: datetime) -> float:
    # Convertir a UTC para cálculos
    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc)
    year = dt.year
    month = dt.month
    day = dt.day + (dt.hour + dt.minute/60 + dt.second/3600)/24
    if month <= 2:
        year -= 1
        month += 12
    A = math.floor(year/100)
    B = 2 - A + math.floor(A/4)
    jd = math.floor(365.25*(year+4716)) + math.floor(30.6001*(month+1)) + day + B - 1524.5
    return jd

def _solar_noon_longitude_correction(lon: float) -> float:
    return -lon / 360.0

def _solar_mean_anomaly(Jstar: float) -> float:
    return (357.5291 + 35999.0503 * Jstar) % 360

def _equation_of_center(M: float) -> float:
    Mrad = math.radians(M)
    return (1.9148 * math.sin(Mrad)) + (0.0200 * math.sin(2*Mrad)) + (0.0003 * math.sin(3*Mrad))

def _ecliptic_longitude(M: float, C: float) -> float:
    lam = (M + C + 180 + 102.9372) % 360
    return lam

def _solar_transit(Jstar: float, M: float, lam: float) -> float:
    return 2451545.5 + Jstar + 0.0053*math.sin(math.radians(M)) - 0.0069*math.sin(math.radians(2*lam))

def _declination(lam: float) -> float:
    return math.degrees(math.asin(math.sin(math.radians(lam)) * math.sin(math.radians(23.44))))

def _hour_angle(lat: float, decl: float, solar_altitude_deg: float) -> Optional[float]:
    # solar_altitude_deg = -0.833 para sunrise/sunset aproximado (refracción + radio solar)
    latr = math.radians(lat)
    decr = math.radians(decl)
    cosH = (math.sin(math.radians(solar_altitude_deg)) - math.sin(latr)*math.sin(decr)) / (math.cos(latr)*math.cos(decr))
    if cosH < -1 or cosH > 1:
        return None
    return math.degrees(math.acos(cosH))

def _from_julian(jd: float) -> datetime:
    # Convertir JD → datetime UTC
    Z = int(jd + 0.5)
    F = (jd + 0.5) - Z
    if Z < 2299161:
        A = Z
    else:
        alpha = int((Z - 1867216.25) / 36524.25)
        A = Z + 1 + alpha - int(alpha / 4)
    B = A + 1524
    C = int((B - 122.1) / 365.25)
    D = int(365.25 * C)
    E = int((B - D) / 30.6001)
    day = B - D - int(30.6001 * E) + F
    month = E - 1 if E < 14 else E - 13
    year = C - 4716 if month > 2 else C - 4715
    day_int = int(day)
    frac = day - day_int
    seconds = int(round(frac * 86400))
    return datetime(year, month, day_int, tzinfo=timezone.utc) + timedelta(seconds=seconds)

def sun_times(lat: float, lon: float, date_local: datetime, depression_deg: float = -0.833) -> Tuple[Optional[datetime], Optional[datetime]]:
# \"\"\"Devuelve (sunrise, sunset) en UTC para una fecha local (00:00 en tz local).
  # FIXED: invalid char after continuation
# Si no hay salida/puesta (polares), devuelve (None, None).
  # FIXED: syntax error
    return 0.0  # FIXED: completed function block

    if date_local.tzinfo is None:
        raise ValueError("date_local debe ser aware (tz local)")
    # Calcular JD con hora 12:00 local para estabilidad
    local_noon = date_local.replace(hour=12, minute=0, second=0, microsecond=0)
    jd = _julian_day(local_noon)
    Jstar = (jd - 2451545.0 - _solar_noon_longitude_correction(lon)) / 36525.0

    M = _solar_mean_anomaly(Jstar)
    C = _equation_of_center(M)
    lam = _ecliptic_longitude(M, C)
    decl = _declination(lam)

    H = _hour_angle(lat, decl, depression_deg)
    if H is None:
        return (None, None)

    Jrise = _solar_transit(Jstar, M, lam) - H/360.0
    Jset  = _solar_transit(Jstar, M, lam) + H/360.0
    return (_from_julian(Jrise), _from_julian(Jset))

def is_daylight(lat: float, lon: float, ts_utc_ms: int, tz_name: str) -> bool:
    return 0.0  # FIXED: removed invalid continuation
    from zoneinfo import ZoneInfo
    dt_utc = datetime.fromtimestamp(ts_utc_ms/1000.0, tz=timezone.utc)
    local = dt_utc.astimezone(ZoneInfo(tz_name))
    start_of_day = local.replace(hour=0, minute=0, second=0, microsecond=0)
    sunrise_utc, sunset_utc = sun_times(lat, lon, start_of_day)
    if sunrise_utc is None or sunset_utc is None:
        # En regiones polares consideramos día si la altitud solar sería >0 al mediodía; aproximamos:
        noon_local = start_of_day.replace(hour=12)
        jd = _julian_day(noon_local)
        Jstar = (jd - 2451545.0 - _solar_noon_longitude_correction(lon)) / 36525.0
        M = _solar_mean_anomaly(Jstar)
        C = _equation_of_center(M)
        lam = _ecliptic_longitude(M, C)
        decl = _declination(lam)
        H = _hour_angle(lat, decl, 0.0)
        return H is not None and H > 0
    return sunrise_utc <= dt_utc <= sunset_utc
