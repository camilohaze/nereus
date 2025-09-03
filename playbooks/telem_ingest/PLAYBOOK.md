# Playbook – Telemetría firmada end‑to‑end
- `data/configs/telemetry_sign.yaml`: clave y expiración.
- Firmar en commsd y verificar en telem_ingest.


## Claves rotativas (KID)
- Verificar firma con `active_kid` y validación con claves previas.


## Rotación programada de claves (KID)
- Configurar `rotation.rotate_every_hours` y `rotation.order` en `telemetry_sign.yaml`.
- Ejecutar `KeyRotation.maybe_rotate()` desde cron/daemon.
