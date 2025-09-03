# PENDING (delta vs. todo lo solicitado desde 17.2.0)

1) **Gateway** como única puerta:
   - Faltan proxies para *todos* los servicios restantes (hoy están AIS/Forecast).

2) **Observabilidad avanzada ML**:
   - Dashboards/alertas de latencia de inferencia, MAE/MAPE por modelo/versión y drift (PSI/KS).

3) **Canary/rollback de modelos** en Gateway (ruteo porcentual por versión).

4) **Artifact store externo** (en vez de FS local `data/models`), con retención y firmas.

5) **Rate-limit Redis aplicado** a *todas* las rutas sensibles (hoy aplicado a IA; extender).

6) **RBAC/ABAC fino** por ruta y acción (policy granular por roles y servicios).

7) **Mensajería**: asegurar uso de la fachada en *todos* los servicios (quitar clientes directos).

8) **Planner**:
   - Integrar **tz auto** y **prioridad de polígonos** en el flujo principal de ruteo (hoy expuesto como endpoint de scoring).

9) **QGIS**:
   - Conectar `service_qgis` en los adaptadores del planner (capas y estilos) con ejemplos/playbook.

10) **Retención**:
    - Jobs de rotación/compresión (`data/runtime/*.jsonl`, logs, modelos antiguos) y políticas documentadas.

11) **Device Twin** (capabilities HW/sim) y validación de comandos previos a ejecución.

12) **Gestión de secretos** (Vault/Secret Manager) y rotación de credenciales (JWT/DB/NATS/MQTT).

13) **SLOs & runbooks** por servicio (hoy checklists básicos).

14) **Tests** (cuando lo pidas):
    - Golden tests ML, E2E pipeline y RBAC/rate-limit.
