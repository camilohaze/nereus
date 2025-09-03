# Playbook: route_planner_multi

## Endpoints
- `GET /health`
- `POST /routes/pareto`

## Operación
1. Enviar candidatos con `distance_nm`, `risk_score`, `energy_cost`.
2. Recibir frente de Pareto filtrado.
3. Métricas en `/metrics`.
