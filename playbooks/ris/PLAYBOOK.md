# Playbook — libs/ris

## Concepto
RIS puntúa cada enlace por latencia, pérdida, ancho de banda, costo, prioridad y jitter.

## Uso
- Inyecta estados por ENV (LTE_UP=1, LTE_LAT=120, LTE_BW=500, etc.) o por JSON en `data/runtime/comms/status_<name>.json`.
- `services/commsd` llama `choose_best(...)` periódicamente y conmuta sin cortes.

## Señales mínimas por enlace
```
{ "up": true, "lat": 120, "loss": 0.5, "bw": 500, "cost": 2, "prio": 2, "jitter": 15 }
```
