# CHECKLIST – libs/reports

## Objetivo
Generar reportes CSV/JSON (opcional .gz) a partir de series de tiempo (Timescale/PG o `service-timeseriesd` HTTP).

## API
- `ReportRequest(name, streams?, start_ts?, end_ts?, format='csv', compress=True)`
- `ReportGenerator(base_dir='/data/reports', timeseries_url=ENV|arg)`
  - `generate(req) -> Path` (archivo en `base_dir`)
  - `list_reports() -> [{file, size, mtime}]`

## Backends soportados
- **HTTP**: si `TIMESERIES_URL` empieza por `http(s)://` → llama `GET /v1/streams` (descubrimiento) y `GET /v1/series/{stream}?start&end&limit&order` (si `streams` no se especifica se usa descubrimiento).
- **Postgres**: si `TIMESERIES_URL` es `postgres://`|`postgresql://` → consulta `SELECT ts, payload FROM <TS_TABLE|telemetry> WHERE stream=$1 AND ts ... ORDER BY ts ASC LIMIT 100000`.

## Seguridad
- Nombre del reporte validado (sin `..` ni `/`) y salida protegida con path seguro.
- Límite de filas por stream (100k) para evitar OOM.

## Variables .env
- `TIMESERIES_URL=` (http(s) o postgres)
- `TS_TABLE=telemetry`
- `REPORTS_DIR=/data/reports` (si no se pasa desde el Gateway)

## Pruebas de humo
- Con `TIMESERIES_URL=http://timeseriesd:18048`:
  - `GET /v1/streams` debe devolver `{"items":[...]} (opcional)`.
  - `POST /v1/reports/generate` (Gateway) crea un `.csv.gz`.
- Con `TIMESERIES_URL=postgres://...` (Timescale):
  - Existen columnas `stream text`, `ts bigint`, `payload jsonb`.
