# CHECKLIST — ROS2 (perfil `ros2`)

## Variables y build
- [ ] `.env`: `SIM_ROS2_ENABLE=1`, `ROS_DOMAIN_ID` definido.
- [ ] Rebuild de `service_sim_orchestrator-ros2` si cambiaste `SIM_ROS2_ENABLE`.
- [ ] Base con `rclpy` instalado (se instala si `SIM_ROS2_ENABLE=1`).

## Compose
- [ ] Levantar con `--profile ros2` (junto a `core` si aplica).
- [ ] Health del servicio estable en ~10s.

## Pruebas dentro del contenedor
- [ ] `ps -ef | grep nereus_heartbeat` presente.
- [ ] (Opcional) `ros2 topic list` muestra al menos heartbeat si CLI disponible.

## Red/DDS
- [ ] `ROS_DOMAIN_ID` homogéneo en productores/consumidores.
- [ ] Si necesitas descubrimiento fuera del contenedor: evaluar unicast DDS o red del host (solo para pruebas puntuales).

## Observabilidad
- [ ] Logs cada 1s (heartbeat) sin errores de init/shutdown.
- [ ] Métrica de “ticks” de heartbeat expuesta si corresponde.
