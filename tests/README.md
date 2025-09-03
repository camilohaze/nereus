# Pruebas Nereus (v16.29, build 2025-08-22T15:40:49.196876Z)

## Requisitos
```
python -m pip install -r tests/requirements.txt
```

## Ejecutar
```
make test
```

- `tests/integration/test_controller_alert_action.py` valida:
  - Autenticación Bearer
  - Acciones permitidas vs no permitidas
  - Dispatch correcto a servicios (mocked con `requests-mock`)
  - Propagación de errores downstream

- `tests/integration/test_alert_receiver_dryrun.py` valida:
  - Receptor de alertas funciona y realiza **dry-run** si no hay `CONTROLLER_URL`.
