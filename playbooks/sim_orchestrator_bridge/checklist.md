
# Checklist — Sim Orchestrator (Bridge + ROS2)

- [ ] `/health` 200 (público)
- [ ] `/ready` 200 con `STRICT_READY_QGIS=true` y rutas existentes
- [ ] `PROTECT_OPENAPI=true` en prod → `/openapi.yaml` pide auth
- [ ] `redis_up{service="bridge"} == 1` (si `REDIS_URL` definido)
- [ ] `bridge_queue_tokens_available` presente y varía con jobs
- [ ] Creación de job devuelve `job_id` y respeta `Idempotency-Key`
- [ ] Cancelación pasa a estado `canceled`
- [ ] Geocercas STRICT → 400 si cruza área `deny`
- [ ] Cuotas → 429 al exceder límite por minuto
- [ ] Artifacts descargables (local o S3 redirect)
- [ ] Métricas expuestas y dashboard/alertas cargadas
- [ ] Contenedores no‑root + `read_only: true` + volúmenes RW `artifacts`, `state`
