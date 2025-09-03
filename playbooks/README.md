# Playbooks — Nereus

Guía rápida para operar componentes críticos. Cada carpeta contiene **CHECKLIST.md** (previo a despliegue/operación) y **RUNBOOKS.md** (resolución de incidentes).

## Índice
- [api_gateway](./api_gateway/)
  - [CHECKLIST](./api_gateway/CHECKLIST.md)
  - [RUNBOOKS](./api_gateway/RUNBOOKS.md)
- [router_planner](./router_planner/)
  - [CHECKLIST](./router_planner/CHECKLIST.md)
- [geofence](./geofence/)
  - [CHECKLIST](./geofence/CHECKLIST.md)
- [timeseriesd](./timeseriesd/)
  - [CHECKLIST](./timeseriesd/CHECKLIST.md)
- [sim_orchestrator](./sim_orchestrator/)
  - [CHECKLIST](./sim_orchestrator/CHECKLIST.md)
  - [RUNBOOKS](./sim_orchestrator/RUNBOOKS.md)

## Perfiles en producción (compose.prod.yml)
Los servicios están categorizados en perfiles para activar subconjuntos sin cambiar nombres ni puertos:

- `core`: gateway, timeseriesd, planners (multi & qgis), geofence, alerts, telem-ingest
- `sim`: sim_orchestrator-bridge, sim_orchestrator-ros2, hil
- `aux`: ais, commsd, dtn, forecast, ml-inference, ota-update, replay, report-service, derived-metrics-exporter, geofence-edit

### Comandos de ejemplo

Levantar **core + sim**:
```bash
docker compose -f deploy/compose.prod.yml --profile core --profile sim up -d
```

Levantar solo **core**:
```bash
docker compose -f deploy/compose.prod.yml --profile core up -d
```

Incluir además **aux** temporalmente:
```bash
docker compose -f deploy/compose.prod.yml --profile core --profile aux up -d
```

> Tip: para ver qué servicios están activos por perfil, inspecciona `deploy/compose.prod.yml` (clave `profiles:` por servicio).

- [can](./can/)
  - [RUNBOOKS](./can/RUNBOOKS.md)
- [ros2](./ros2/)
  - [RUNBOOKS](./ros2/RUNBOOKS.md)

- [can](./can/)
  - [CHECKLIST](./can/CHECKLIST.md)
- [ros2](./ros2/)
  - [CHECKLIST](./ros2/CHECKLIST.md)
