
# Nereus — Smoke Packs (QGIS + CSV)

Incluye dos flujos de validación end‑to‑end:
- **QGIS** (requerido por defecto en v18.4_qgisreq).
- **CSV** (solo si el Bridge tiene `ALLOW_CSV=true`).

## Contenido
- `smoke_qgis.sh` — flujo con capas QGIS obligatorias.
- `smoke_csv.sh`  — flujo alterno con CSV (verifica que `ALLOW_CSV=true` en el Bridge).
- `job_qgis.json` — payload QGIS.
- `job_csv.json`  — payload CSV.
- `.env.sample`   — variables ejemplo.
- `verify_artifacts.py` — verificador de artifacts/firmas.
- **Makefile**    — atajos: `smoke-qgis`, `smoke-csv`, `clean` (puedes correr `make -C tools/smoke <target>`).

## Requisitos
- `curl`, `jq`, y `python3` disponibles en el host desde el que lanzas el smoke.
- Servicios Bridge (18024) y ROS2 (18025) levantados.
- Capas disponibles en el contenedor según el flujo:
  - **QGIS**: monta `data/maps` → `/app/data/maps` (GeoTIFF/NetCDF/GeoJSON).
  - **CSV** : monta `data/csv`  → `/app/data/csv`  (ver esquemas abajo).

## Esquemas CSV mínimos (para `job_csv.json`)
- `/app/data/csv/currents.csv`:
  ```csv
  lat,lon,u_mps,v_mps,timestamp
  10.9000,-74.1000,0.10,0.05,2025-07-30T00:00:00Z
  ```
- `/app/data/csv/bathymetry.csv`:
  ```csv
  lat,lon,depth_m
  10.9000,-74.1000,120
  ```
- `/app/data/csv/coastline.geojson` (opcional): línea de costa válida (EPSG:4326).

> El Bridge validará presencia/columnas básicas mediante `validate_csv(...)`. Ajusta los nombres si tu validador exige otro esquema.

## Uso rápido
```bash
unzip Nereus_tools_smoke_v2.zip -d ./Nereus/
cp Nereus/tools/smoke/.env.sample Nereus/tools/smoke/.env
make -C Nereus/tools/smoke smoke-qgis
# o, si activaste CSV en el Bridge:
make -C Nereus/tools/smoke smoke-csv
```
