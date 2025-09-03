
# Playbook — ML Experiments (consolidado)

1. Ejecutar entrenamiento experimental:
   ```bash
   python -m libs.ml.experiments.train_experiment
   ```
   - Esto guarda artefactos en `data/models/<model>/version/`, registra y promueve el modelo.

2. Evaluar:
   ```python
   from libs.ml.experiments.eval_experiment import run_eval
   run_eval("data/models/nereus_reg/1.0.1/model.json", X, y)
   ```

3. Firmar:
   ```python
   from libs.ml.experiments.package_and_sign import package_and_sign
   package_and_sign("data/models/nereus_reg/1.0.1/model.json")
   ```
