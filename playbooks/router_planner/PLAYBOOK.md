# Playbook – Planner Multi-Objetivo + SLAM
- Ajustar `data/configs/router_multiobj.yaml`.
- Validar que mayor calidad SLAM reduzca score total a igual meteo.

## Simulador de rutas (energía/ETA)
- Definir rutas como listas de segmentos con `dist_nm`.
- Proveer `env` con `wave_h`, `wind_kn`, `current_kn` (constante o por segmento).
- Invocar `RouteSimulator.simulate(...)` y comparar `best_cost` vs `best_eta`.

## EcoRoute (energía + ETA)
- Configurar `data/configs/eco_route.yaml`.
- Usar `EcoRoutePlanner.choose(...)` con rutas, ambiente y SOC.
- Si el plan energético no llega con SOC ≥ `battery_min_pct`, aplica penalización.

## Uso con feedback energético
- Preferir `choose_with_feedback` para ajustar score según consumo real.

## EcoRoute online + mar en tiempo real
- Usar `choose_online_realtime(capsule_id, routes, env, speed_kn, battery_pct, distance_nm)`.
- Revisa `sea_speed_cap` y `sea_weights` en la respuesta.


## Policy-Aware Planner
- Definir áreas en `data/configs/policy_areas.yaml` (NoGo/SoftGo).
- Usar `services/router_planner/policy_aware.py: PolicyAwareRoute.choose(...)` con rutas que incluyan `waypoints`.
- Las violaciones **NoGo** se descartan; **SoftGo** aplica `penalty`.

## Explicabilidad de rutas
- Usar `services/router_planner/explain.py: explain_choice(...)`.
- Si se pasa `signer` (p.ej. `telemetry_sign.sign`), retorna sobre `router/rationale`.
