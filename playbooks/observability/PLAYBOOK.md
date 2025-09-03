# Playbook – Auditoría criptográfica de artefactos
- Cargar `data/configs/integrity_hmac.yaml`.
- Generar manifest con `build_manifest(.)` y firmar/verificar.
- Comparar contra manifest previo antes de un release.

## Auditoría continua
- Ajustar `schedule.period_minutes`.
- Ejecutar `run_once('.')` vía cron/daemon y revisar `diff`.

## Dashboards JSON (integridad/seguridad)
- Consumir `services/observability/dashboard.py: integrity_dashboard()`.
- Exponer vía tu gateway/CLI para auditorías.

## Key Health & Alarms
- Ajustar `data/configs/key_health.yaml`.
- Consumir `key_health()` para estado OK/WARN/CRIT y alarmas.

## Alertas de Key Health → telem_ingest
- Configurar `data/configs/alerts.yaml` (topic, throttle, log).
- Ejecutar `maybe_emit_key_health()` y enrutar a `publish_alert_envelope`.

## Correlación alertas ↔ integridad
- Ejecutar `correlate(alerts_log, last_manifest, prev_manifest)`.
- Revisar `findings` cuando haya cambios en rutas sensibles.

## Sellado temporal (cadena HMAC)
- Configurar `data/configs/timestamper.yaml`.
- Usar `stamp_manifest_signature()` tras `crypto_audit_runner.run_once('.')`.

## Rotación/backup de cadena temporal
- Configurar umbral `rotation.max_lines` y `archive_dir` en `timestamper.yaml`.
- Usar `rotate_if_needed()` tras sellos intensivos.

## Export de SecOps snapshot
- Ejecutar `observability/secops_export.py: export_snapshot()`.
- Artefacto en `observability/exports/secops-<ts>.json`.

## Config Ledger (event-sourced, HMAC)
- Config: `data/configs/config_ledger.yaml`.
- Ejecutar `scan_and_record()` en CI o al desplegar; verificar con `verify_ledger()`.

## Sentinel (invariantes)
- Configurar `data/configs/sentinel.yaml`.
- `evaluate(metrics)` devuelve findings y acciones sugeridas.
- Integrado en `selfcheck.snapshot()` si está habilitado.
