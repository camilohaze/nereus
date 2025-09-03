
# Playbook – API Gateway Security Hardening
- Revisar `data/configs/api_security.yaml`
- Validar verificación JWT (HMAC-SHA256) y rate-limit por IP/ruta.
- Checklist:
  - [ ] Token válido pasa; expirado o firma incorrecta falla
  - [ ] Rate-limit aplica por bucket/burst configurado

## Endpoint interno de observabilidad
- Enrutar `/_internal/obs` a `internal.get_observability_snapshot` (JWT + rate-limit).
- NO exponer públicamente; uso interno del Gateway.

## Self‑check agregado
- Exponer `/_internal/selfcheck` a `internal.get_selfcheck_snapshot`.
- Cada servicio registra su proveedor en `services/observability/selfcheck.register`.

## Endpoint interno SecOps
- Habilitar en `data/configs/api_internal.yaml` (`enable_secops: true`).
- Enrutar `/_internal/secops` a `internal.get_secops_snapshot` (JWT + rate-limit).

