
# QoS Adaptativo de Telemetría

## Config
- `data/configs/telemetry_qos.yaml`
  - `priorities`: listas de prefijos de tópico por clase.
  - `limits`: mensajes/segundo por clase.
  - `downsampling`: 1 de cada N para clases no críticas.

## Activación
- `services/commsd/main.py` importa `services.commsd.hook_qos` (no intrusivo).
- El hook envuelve `publish/send/emit` si existe y aplica `should_send(topic)`.

## Verificación
- Ver logs de drop rate en congestión (si se instrumenta) y estabilidad de `selfcheck`.
