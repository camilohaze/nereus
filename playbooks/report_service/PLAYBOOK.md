# Playbook — services/report_service

## Checklist
- [ ] `data/configs/report_service.yml` válido
- [ ] Fuentes en `data/runtime/*` y `data/runtime/telem_store/*` existen
- [ ] Volumen `data/reports/` con permisos

## Endpoints
- GET /health
- GET /mission/{id}/summary
- GET /mission/{id}/timeline
- GET /export/{id}.json|csv|geojson

## Métricas
- `report_requests_total{type}`, `report_generated_total{format}`, `report_size_bytes`
