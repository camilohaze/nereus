# Playbook – Loop‑Closure por cápsula + Fail‑Silent
- `data/configs/slam_loop.yaml`: `per_capsule: true` y `path_template` por `C1..C7`.
- Verificar persistencia por cápsula (crear C1/C3 y confirmar archivos separados).
- Validar `Fail‑Silent` de navstack ante `sensor_fault`/`geofence_violation`.


## Rotación/Compactación por cápsula
- Ajustar `rotation.max_items_per_file` y `max_files_per_capsule`.
- Validar que se roten archivos `loop_db_XXXX.json` por cápsula.
