
# Playbook — Sim Orchestrator ROS2

> Servicio backend de simulación/ejecución. Exposición mínima HTTP (si aplica) y /metrics.
> Supone Bridge disponible en `${BRIDGE_BASE_URL}`.

## 0) Salud básica
```bash
curl -s http://localhost:18025/health || true   # si existe
curl -s http://localhost:18025/metrics | head   # Prometheus
```

## 1) Conexión con Bridge
```bash
curl -s -H "X-API-Key: $API_KEY" ${BRIDGE_BASE_URL:-http://sim_orchestrator_bridge:18024}/health
```

## 2) ROS2 runtime
```bash
# Dominio y rmw
echo "ROS_DOMAIN_ID=${ROS_DOMAIN_ID:-42}"
echo "RMW_IMPLEMENTATION=${RMW_IMPLEMENTATION:-rmw_cyclonedds_cpp}"
# Opcional CycloneDDS XML
[ -n "$CYCLONEDDS_URI" ] && echo "CYCLONEDDS_URI=$CYCLONEDDS_URI"
```

## 3) Prueba de job despachado
- Crea un job desde Bridge (ver playbook del Bridge) y verifica logs de ROS2:
```bash
docker logs -n 100 sim_orchestrator_ros2
```

## 4) Observabilidad
- Confirma `/metrics` expuesto y scrapeado por Prometheus.
- Revisa latencias y errores en coordinación con Bridge.
