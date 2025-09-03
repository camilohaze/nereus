# Checklist de operación: sim_orchestrator

- [ ] `ENVIRONMENT` definido (dev/prod)
- [ ] Arranque correcto (sin Tracebacks)
- [ ] Logs con `[TRACE] service_boot`
- [ ] Integraciones internas resueltas (imports ok)
- [ ] Sin `/healthz` expuesto
- [ ] Sin prefijos `/v*` en endpoints
- [ ] Observabilidad activa (trazas y errores)
- [ ] Sin mocks, sin datos quemados
