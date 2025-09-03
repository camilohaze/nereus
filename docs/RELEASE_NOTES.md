# Nereus v19.3.0 – Notas de versión

- Fase 1–5 completadas (limpieza, robustez, IA, E2E y ROS opcional).
- Fase 6: documentación operativa (playbooks + checklists) y smoke tests.
- Sin cambios de puertos ni nombres de contenedores.
- Sin endpoints `/healthz` y sin prefijos `/v*`.


- v19.3.9: API Gateway con JWT central (HS256), propagación de headers internos; controller acepta X-Internal-Auth.

- v19.3.10: Guardia interna global `X-Internal-Auth` en apps y servicios (middleware), gateway exige JWT y propaga headers internos; `/throttle` protegido.

- v19.3.11: Controller migra a **solo JWT** (via gateway). Se elimina `CONTROLLER_TOKEN` y se exige `X-Internal-Auth`.

- v19.3.14: Guardrail CI que valida que `.env.sample` incluya todas las variables usadas en el código.

- v19.3.17: Unificación de variables duplicadas (ENVIRONMENT vs VAR, etc.) con compatibilidad de lectura; limpieza de `.env`/`.env.sample`. Reporte de componentes que usan TOKEN.

- v19.3.18: Unificación FINAL de variables duplicadas; eliminación de aliases (VAR, NAVSTACK_URL, TIMESERIES_URL); guardrail CI y test de pytest que bloquean reintroducción.

- v19.3.19: Guardrail de lista blanca para `*_URL` canónicas (+ test de pytest).\n

- v19.3.21: Script `sync_env_whitelist.py` (sincroniza _MAP vs whitelist vs .env.sample) y validador de **variables huérfanas** (`check_env_orphans.py`) + tests y CI.

- v19.3.22: `sync_env_whitelist.py` ahora trata **extras** como ERROR salvo si están en `infra_url_allowlist.json`.

- v19.3.24: Se rellenan defaults para todas las variables vacías en `.env` y `.env.sample`; guardrail de CI `check_env_no_empty.py`.

- v19.3.25: Se elimina `REPORT_URL` (no existe contenedor `report`); usar `REPORT_SERVICE_URL` o gateway `/reports/*`. Se marca `REPORT_URL` como **deprecada**.

- v19.3.27: Unificación router_planner → `PLANNER_URL` base (`http://service_router_planner:8000`). Deprecadas `PLANNER_QGIS_URL` y `PLANNER_MULTI_URL`; código deriva `/qgis` y `/multi` desde `PLANNER_URL`.

- v19.3.28: Tests de integración para planner: `/router_planner/multi` y `/router_planner/qgis` vía API Gateway (con JWT), y `/planner/qgis/route` con fallback a multi.

- v19.3.30: Híbrido confirmado. Defaults *_URL directos a nombres reales de compose (app_*/service_*). Planner vía API Gateway (PLANNER_URL). Sin cambios en nombres/puertos. Validadores OK.

- v19.3.31: compose.dev/prod con network_aliases por servicio para hosts internos bonitos (alerts, sensorsd, healthd, etc.). Validador de aliases incluido.

- v19.3.32: Limpieza de token legado (JWT-only). Smokes de disponibilidad: internos por *_URL y prefijos del API Gateway.

- v19.3.33: Aliases adicionales (ia, autopilot, sim-orchestrator-ros2); métricas de smokes y cron runner.
