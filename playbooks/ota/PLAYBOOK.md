
# OTA Seguro A/B

## Config
- `data/configs/ota.yaml`
  - `banks.active/last_ok`: banco activo y último estable.
  - `paths.bankA/bankB/meta`: rutas de artefactos y estado.
  - `policy.require_selfcheck_ok / rollback_on_fail`.

## Flujo
1. `stage(B, <artefactos>)` copia a banco inactivo.
2. `activate("B")` marca banco; conmutación efectiva tras `validate_post_boot()`.
3. Si `selfcheck` falla: rollback automático a `last_ok`.

## Endpoints internos (opcional)
- `get_ota_status` y `post_ota_activate` via API Gateway interno (JWT + rate-limit).
