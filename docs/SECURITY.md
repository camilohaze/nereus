# Seguridad básica de Nereus

- Validación estricta de entradas en endpoints críticos (FastAPI + Pydantic).
- Logs y errores estructurados, sin fugas de información sensible.
- Configuración por `ENVIRONMENT` + `libs/config` (YAML/ENV).
- Sin secretos en repositorio. Variables sensibles por entorno.
