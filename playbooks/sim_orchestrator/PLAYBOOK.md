# Playbook: sim_orchestrator

## Propósito
Componente `sim_orchestrator` del sistema Nereus. Este playbook describe los pasos de operación segura en **desarrollo** y **producción**.

## Arranque
- Validar variables de entorno requeridas (ver sección Configuración).
- Iniciar servicio/app con el `main.py` del componente.
- Confirmar logs de arranque sin errores (`libs.observability` registra `[TRACE] service_boot`).

## Parada
- Detener proceso con señal SIGTERM y validar cierre limpio en logs.

## Configuración
- `ENVIRONMENT`: `dev` o `prod` (obligatorio).
- Config general en `libs/config` (YAML/ENV). Sin valores quemados.

## Observabilidad
- Logs estructurados (`libs.observability`).
- `export_trace()` y `export_error()` disponibles para instrumentación adicional.

## Integraciones
- Las dependencias internas se resuelven vía imports (libs/*). Sin cambios de puertos/containers.

## Troubleshooting
- Revisar trazas de arranque.
- Confirmar imports válidos.
- Revisar configuración efectiva desde `libs/config`.
