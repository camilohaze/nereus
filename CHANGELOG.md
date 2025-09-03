## 19.1.8
- compose.dev.yml = copia de prod + `service_ia` publica `18060:18060`.
- compose.prod.yml sin puertos para IA (expuesto por Gateway/Caddy).
- Invariantes: sin `environment:`, sin `container_name`, `build.context: '..'`, `env_file: - .env`, redes `nereus` (troncal) y `ia` (IA).
## 19.1.9
app_controller:
- Añadidos Dockerfile y requirements propios.
- Endpoints: /health, /metrics y /status (mode=heartbeat|min|operational); POST /mppt/allocate.
- Cableado real a libs (config, observability, messaging NATS/MQTT, timeseries).
- *Nota*: compose dev/prod no modificado por YAML inválido; incluí bloque sugerido en la respuesta.
- .env.sample: variables CONTROLLER_* y URLs de deps con defaults coherentes.
