# Playbook — web/backend (BFF)

## Checklist
- [ ] `data/configs/web_backend.yml` válido
- [ ] `data/runtime/*_state.json` disponibles (o se crean al correr los daemons)
- [ ] /metrics conectado (Prometheus)

## Endpoints
- GET /health
- GET /dashboard/summary → agrega estados de todos los daemons
- GET /dashboard/alerts → aplica reglas duras (≤50 kg, ≤20 m, SOC, temperatura)
