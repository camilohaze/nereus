# RUNBOOKS — sim_orchestrator

## Backlog alto en NATS
Acciones: revisar lag por subject, escalar consumidores, reducir frecuencia de publicación, ajustar TTL/retención.

## ROS2 sin tópicos esperados
Causas: ROS_DOMAIN_ID incorrecto, bridge no subscribe/publica.
Acciones: verificar ROS_DOMAIN_ID; revisar logs ros2; probar echo/list de topics.
