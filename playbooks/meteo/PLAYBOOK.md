
# Playbook – Meteo Realtime

## Objetivo
Ajustar dinámicamente el límite de velocidad (`speed cap`) y los pesos de coste/ETA en EcoRoute según el estado del mar.

## Configuración
- Archivo: `data/configs/realtime_sea.yaml`
  - `enabled`: true|false
  - `speed_cap`: {calm, moderate, rough}
  - `weights_adjust`: {rough_energy_mul, rough_eta_mul}

## Operación
1. Verificar que `services/meteo/realtime.py` esté presente.
2. Consumir:
   - `sea_state_index(wave_h, wind_kn, current_kn)` → etiqueta/severidad.
   - `adjust_for_sea(speed_kn, env)` → `(speed_cap, weights_mul)`.
3. En `EcoRoute` llamar `choose_online_realtime(...)`.

## Observabilidad
- Confirmar en logs/telemetría el `sea_speed_cap` y `sea_weights` de respuesta.

## Rollback
- Desactivar con `enabled: false` en `realtime_sea.yaml`.
