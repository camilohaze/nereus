
# Playbook — Sim Orchestrator (Bridge + ROS2)

> Levanta con los overlays v18.7. Requiere `X-API-Key` válido.

## 0) Checks rápidos
```bash
curl -s http://localhost:18024/health
curl -s -H "X-API-Key: $API_KEY" http://localhost:18024/ready
curl -s -H "X-API-Key: $API_KEY" http://localhost:18024/env
```

## 1) OpenAPI protegido
```bash
curl -i http://localhost:18024/openapi.yaml | head -n1   # 401/403 si PROTECT_OPENAPI=true
curl -i -H "X-API-Key: $API_KEY" http://localhost:18024/openapi.yaml | head -n1  # 200
```

## 2) QGIS listo
```bash
docker exec -it sim_orchestrator_bridge sh -lc 'mkdir -p /app/data/maps/{bathymetry,currents,restricted}'
curl -i -H "X-API-Key: $API_KEY" http://localhost:18024/ready  # 200
```

## 3) Redis distribuido
```bash
curl -s http://localhost:18024/metrics | grep '^redis_up'
curl -s http://localhost:18024/metrics | grep '^bridge_queue_tokens_available'
```

## 4) Crear job (mínimo)
```bash
PAYLOAD='{"route":{"waypoints":[{"x_nm":-74.10,"y_nm":10.90},{"x_nm":-73.90,"y_nm":11.00}]},
"sea_state":2,"energy":{"panels":6,"mppt":6,"bus_limit_w":300.0,"cruise_knots":1.5},
"ocean":{"source":"qgis","layers":{"bathymetry":"/app/data/maps/bathymetry","currents":"/app/data/maps/currents","restricted":"/app/data/maps/restricted"}},
"safety":{"max_payload_kg":50.0,"max_depth_m":20.0},"sim":{"time_dilation":1.0}}'
curl -s -H "X-API-Key: $API_KEY" -H "Content-Type: application/json" -d "$PAYLOAD" http://localhost:18024/v1/jobs
```

## 5) Cancelación
```bash
J=... # job_id
curl -i -H "X-API-Key: $API_KEY" -X POST http://localhost:18024/v1/jobs/$J/cancel
```

## 6) Geocercas estrictas
```bash
echo '{"type":"FeatureCollection","features":[{"type":"Feature","properties":{"policy":"deny"},"geometry":{"type":"Polygon","coordinates":[[[-74.11,10.89],[-74.09,10.89],[-74.09,10.91],[-74.11,10.91],[-74.11,10.89]]]}}]}' > restricted.geojson
curl -i -H "X-API-Key: $API_KEY" -H "Content-Type: application/json" -d "{
  \"route\":{\"waypoints\":[{\"x_nm\":-74.10,\"y_nm\":10.90},{\"x_nm\":-73.80,\"y_nm\":11.15}]},
  \"ocean\":{\"source\":\"qgis\",\"layers\":{\"restricted\":\"$(pwd)/restricted.geojson\"}},
  \"safety\":{\"max_payload_kg\":50.0,\"max_depth_m\":20.0}
}" http://localhost:18024/v1/jobs
```

## 7) Cuotas (429)
```bash
# QUOTA_PER_MIN_BY_KEY=default=2 (en .env)
for i in 1 2 3; do
  curl -s -o /dev/null -w "%{http_code}\n" -H "X-API-Key: $API_KEY" -H "Content-Type: application/json" -d "$PAYLOAD" http://localhost:18024/v1/jobs
done
```

## 8) Artifacts (local/S3)
```bash
# Después de succeeded
curl -s -H "X-API-Key: $API_KEY" http://localhost:18024/v1/jobs/$J/artifact/result.zip -I
```

## 9) Observabilidad
- Prometheus: añade scrape a :18024/metrics y :18025/metrics.
- Carga `deploy/observability/prom_rules.yml`.
- Grafana: importa `deploy/observability/grafana_dashboard_bridge.json`.
