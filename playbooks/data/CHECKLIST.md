# CHECKLIST – libs/data

## Propósito
Fuente única de contratos/validaciones compartidas: series de tiempo, telemetría y planeación de rutas.

## Modelos clave
- **TimeRange**, **Order**: ventanas de tiempo y orden asc/desc.
- **SeriesWriteItem/SeriesWriteRequest** y **SeriesReadQuery**: contratos para `service-timeseriesd`.
- **TelemetryRecord**: forma canónica de respuesta (ts + payload extra).
- **Coordinate/Waypoint/Polygon** (con **priority**) y **PlannerConstraints**/**PlannerRequest**: contratos para router_planner.

## Reglas
- Validación estricta (lat/lon, epoch ms, listas no vacías).
- `schema_hash` disponible para trazabilidad de versiones de contrato.
- Sin dependencias externas de red; sólo Pydantic/typing.

## Uso
- Los servicios consumen estos contratos; no duplicar validaciones locales.
- Auto-TZ/UTC **no** vive aquí (se delega a `libs/utils/tz.py`).

## Pruebas de humo (manual)
- `SeriesWriteRequest(items=[{ts: 1720000000000, value: 1}])` válido; vacío → error.
- `PlannerRequest` con <2 waypoints → error; con polígono con `priority=0` válido.
