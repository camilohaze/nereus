# Compose clean-up (v18.33.2)

- Eliminados servicios legados/unificados:
  - service_route-planner-qgis, service_route-planner-multi → **router_planner** unificado
  - service_geofence-edit → **geofence** unificado
  - service_ml-inference, service_forecast → lógica fusionada (libs/ai + gateway)
  - service_derived-metrics-exporter → integrado en **timeseriesd**
  - service_sim-orchestrator-bridge → integrado en **sim_orchestrator**

- .env.sample: agregadas variables faltantes citadas por compose con valores por defecto (respaldan `${VAR:-default}`).

- No se cambiaron nombres de contenedores activos, puertos ni volúmenes existentes.
