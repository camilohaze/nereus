# CHECKLIST – libs/messaging

## Objetivo
Fachada única para **NATS** y **MQTT** con publicación y suscripción homogéneas, reconexión y métricas.

## API
- `Envelope(schema, schema_version, ts, trace_id, data)` → `to_bytes()` / `from_bytes()`.
- NATS:
  - `NatsPub(url?, subject_prefix?).connect()/publish(topic, Envelope)`
  - `NatsSub(url?, topic, queue?, subject_prefix?).connect(on_message: async fn(Envelope))`
- MQTT:
  - `MqttPub(host?, port?, topic_prefix?).connect()/publish(topic, Envelope, qos=0, retain=False)`
  - `MqttSub(host?, port?, topic, topic_prefix?).connect(on_message: fn(Envelope))`

## Métricas Prometheus
- `messaging_published_total{broker,topic}`, `messaging_received_total{broker,topic}`
- `messaging_connection_state{broker}` (1 = conectado)

## Variables .env (defaults seguros)
- `NATS_URL=nats://nats:4222`
- `MQTT_HOST=mqtt`, `MQTT_PORT=1883`

## Notas
- NATS es **asyncio**; MQTT usa **hilo** con loop interno.
- Prefijos (`subject_prefix`/`topic_prefix`) permiten namespacing por servicio o entorno.
- Manejo de errores silencioso en callbacks para no romper la suscripción (agregar logging en servicios).

## Pruebas de humo
- Publicar `Envelope(schema="telemetry.v1", data=...)` y recibirlo en el otro extremo con el mismo prefijo y topic.
