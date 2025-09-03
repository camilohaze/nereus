
# Bridge Hardening (v18.6)

## Producción (recomendado)
- `PROTECT_OPENAPI=true` → protege `/openapi.yaml` con `require_auth`.
- `STRICT_READY_QGIS=true` y `QGIS_READY_PATHS=/app/data/maps/bathymetry,/app/data/maps/currents,/app/data/maps/restricted`.
- `STRICT_GEOFENCE_VALIDATE=true` con `shapely` instalado.
- Activar `JANITOR_*` (artifact TTL, jobs TTL, JTI TTL).
- (Opcional) S3: `S3_BUCKET` y `S3_PREFIX`, credenciales via IAM o env.

## Métricas adicionales
- `bridge_queue_slots_available` (gauge).
- `jobs_started_total`, `jobs_canceled_total` (counters).
- `artifacts_bytes_written_total` (counter).

## Notas
- Cuotas/backpressure son in‑memory; para multi‑réplica usar backend distribuido (futuro overlay Redis).
