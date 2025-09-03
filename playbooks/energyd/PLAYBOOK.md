# Playbook – Regeneración PID + guardas térmicas
- Ajustar `data/configs/regen_pid.yaml` (kp,ki,kd,imax,t°).
- Validar `allow_regen()` y respuesta PID dentro de límites.


## Planeación energética multi‑día
- Configurar `data/configs/energy_planner.yaml`.
- Invocar `EnergyPlanner.plan(distance_nm, battery_pct, inputs)` y validar `eta_h`/`energy_units`.


## Feedback de energía → EcoRoute
- Configurar `data/configs/energy_feedback.yaml`.
- Inyectar muestras con `EnergyFeedback.update(predicted, measured)`.
- `EcoRoutePlanner.choose_with_feedback(...)` ajusta `energy_weight` dinámicamente.

## Calibración por cápsula
- Configurar `data/configs/energy_profiles.yaml`.
- Actualizar muestras con `ProfileCalibrator.update_from_sample(Cx, profile, predicted, measured)`.
- `EnergyPlanner.set_capsule("C#")` aplica overrides antes de planificar.

