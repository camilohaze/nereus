# CHECKLIST – libs/utils (tz + solar)

## tz.py
- `infer_tz(lat, lon, default_tz=None) -> str|None`:
  - Usa `timezonefinder` si está instalado; de lo contrario devuelve `default_tz`/`None`.
- `utc_offset_minutes(lat, lon, at_ts_ms=None, default_tz=None) -> int|None`:
  - Calcula offset (incluye DST) usando `zoneinfo` + `infer_tz`.
- `to_aware_dt(ts_ms, tz_name=None)` y `to_epoch_ms(dt)`.

> **Dependencias:** `timezonefinder` opcional. Servicios que pidan auto-TZ deben incluirlo en su `requirements.txt`.

## solar.py
- `sun_times(lat, lon, date_local: aware) -> (sunrise_utc, sunset_utc)` (NOAA simplificado).
- `is_daylight(lat, lon, ts_utc_ms, tz_name) -> bool` (usa `zoneinfo` para fecha local).

## Integración sugerida
- En planeación/energía: determinar ventana solar con `infer_tz` → `is_daylight`.
- En endpoints, si `tz` no se envía: **auto** por coordenadas; permitir override explícito.

## Pruebas de humo
- Bogotá (~4.7110,-74.0721) → `infer_tz` ≈ `America/Bogota`; offset -300 min (sin DST).
- Madrid (~40.4168,-3.7038) en julio → offset +120 min; en enero → +60 min.
