# Checklist de operación: controller

- [ ] `ENVIRONMENT` definido (dev/prod)
- [ ] Arranque correcto (sin Tracebacks)
- [ ] Logs con `[TRACE] service_boot`
- [ ] Integraciones internas resueltas (imports ok)
- [ ] Sin `/healthz` expuesto
- [ ] Sin prefijos `/v*` en endpoints
- [ ] Observabilidad activa (trazas y errores)
- [ ] Sin mocks, sin datos quemados
- [ ] `ALLOW_ALERT_ACTIONS` activo para habilitar `/alert_action` y `X-Internal-Auth` presente (inyectado por el API Gateway con JWT)
