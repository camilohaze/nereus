# RUNBOOK — ROS2 en sim_orchestrator

> Objetivo: habilitar un nodo ROS2 mínimo (heartbeat) en `service_sim_orchestrator-ros2` (perfil `ros2`).

## A. Build con rclpy (opcional)
En `.env`:
```
SIM_ROS2_ENABLE=1
ROS_DOMAIN_ID=0
```
Rebuild sólo orquestador (dev/prod según corresponda):
```bash
docker compose -f deploy/compose.prod.yml build service_sim_orchestrator-ros2
docker compose -f deploy/compose.prod.yml --profile core --profile ros2 up -d service_sim_orchestrator-ros2
```

## B. Verificación dentro del contenedor
```bash
docker compose exec service_sim_orchestrator-ros2 bash -lc '
  which ros2 || echo "ros2 CLI no presente (ok si solo usamos rclpy minimal)"
  env | egrep "ROS_|RMW|CYCLONEDDS" || true
  ps -ef | grep nereus_heartbeat || true
'
```

## C. Descubrimiento DDS (si no aparecen topics)
- Asegura misma `ROS_DOMAIN_ID` en productores/consumidores.
- Si necesitas multicast de descubrimiento fuera del contenedor, evalúa:
  - crear puente DDS unicast (CYCLONEDDS_URI con `AllowMulticast false` y peers unicast), o
  - arrancar con red del host **temporalmente** (solo para pruebas puntuales).

## D. Logs y salud
- Revisa logs del adapter `ros2` (heartbeat cada 1s).
- Healthcheck del servicio debe estabilizar en ~10s.

## E. Rollback
- `SIM_ROS2_ENABLE=0` y reiniciar el servicio para desactivar el nodo.
```bash
docker compose -f deploy/compose.prod.yml up -d service_sim_orchestrator-ros2
```
