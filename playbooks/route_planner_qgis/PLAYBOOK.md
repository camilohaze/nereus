# Playbook: route_planner_qgis

## Endpoints
- `GET /health`
- `POST /routes/plan`

## Operación
1. Enviar `MissionPlan` con `start [lon,lat]` y `goal [lon,lat]`.
2. Recibir hasta 5 alternativas ordenadas por riesgo.
3. Ver métricas en `/metrics`.
