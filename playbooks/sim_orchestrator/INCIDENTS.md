# sim_orchestrator — INCIDENTS Runbook

## A) No aparecen tópicos o nodos
1. Entrar al contenedor y cargar entorno:
   ```bash
   docker exec -it service_sim_orchestrator bash
   source /opt/ros/$ROS_DISTRO/setup.bash
   [ -f /ws/install/setup.bash ] && source /ws/install/setup.bash
   ros2 node list
   ros2 topic list
   ```
2. Verifica `ROS_DOMAIN_ID` en contenedor y productores/consumidores.
3. Revisa logs en **Loki** (filtro `compose_service="service_sim_orchestrator"`).

## B) QoS mismatch (suscriptor no recibe)
1. Revisa QoS de ambos lados (`ros2 topic info -v <topic>`).
2. Alinear `Reliability`, `Durability`, `History`, `Depth`.
3. Reiniciar el nodo afectado si cambiaste QoS.

## C) Crash o exit code en arranque
1. Logs del servicio (`docker compose logs -f service_sim_orchestrator`).
2. Verifica `colcon build` correcto (reconstruye imagen si cambió el código).
3. Paquetes/recursos ausentes → ejecutar `rosdep install` (ya se ejecuta en build).

## D) Descubrimiento intermitente en multi-host
1. Asegura puertos de DDS abiertos en red y políticas de firewall.
2. Si usas Fast-DDS, valida `FASTDDS_DISCOVERY_SERVER`/profiles.
3. Considera forzar Unicast o Discovery Server para entornos restringidos.

## E) Latencia elevada o jitter
1. Ver métricas en Grafana (CPU/RAM I/O del host y contenedor).
2. Asegura *pinning* o límites razonables de recursos si hay contención.
3. Sincroniza tiempo (NTP) para evitar skew.

## F) Integración con NATS/MQTT/rosbridge (si aplica)
1. Confirma endpoints/credenciales desde `.env`/compose.
2. Verifica conectividad (`telnet host puerto` o `curl` HTTP si aplica).
3. Observa el flujo en dashboards de **Gateway/NATS/MQTT**.

---
**Escalada**: anexa capturas de Grafana (panel y rango), logs de arranque, `ros2 node list/topic list` y valores de `.env` no sensibles.
