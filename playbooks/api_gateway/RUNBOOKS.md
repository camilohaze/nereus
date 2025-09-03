# RUNBOOKS — api_gateway

## Incidente: fallback continuo a multi
Síntoma: driver="multi(fallback)" de forma persistente.
Causas:
1) service_route-planner-qgis caído o >15s.
2) PyQGIS requerido pero no habilitado (QGIS_ENABLE_NATIVE=1 + ROUTER_PLANNER_BASE_IMAGE=qgis/qgis).

Acciones:
1) docker compose ps service_route-planner-qgis
2) Revisar logs del planner qgis
3) Si requiere PyQGIS: habilitar flags e imagen y rebuild sólo de qgis
4) Verificar conectividad desde Gateway (curl interno)

SLO/alerta: tasa de fallback >5% durante 5 min.
