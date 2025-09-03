# API Gateway: Unified Routes

- `POST /routes/plan_unified` → combina QGIS y Pareto (si hay candidatos) y devuelve hasta 5 alternativas ordenadas por riesgo y distancia.

### Body ejemplo
```json
{
  "mission_id": "MX",
  "vessel_id": "NEREUS",
  "start": [-74.1, 4.6],
  "goal": [-74.2, 4.7],
  "candidates": [{"distance_nm":10,"risk_score":0.2,"energy_cost":5}]
}
```

## Pesos y SWH
- `weights`: `{ risk: 0..1, energy: 0..1, distance: 0..1 }` (normalizados internamente)
- `swh`: altura de ola significativa (m), normalizada 0..5 m.
- `swh_weight`: peso adicional aplicado sobre el riesgo por mar.

## Política de ruteo
- `GET /routes/policy` → ver preset actual (`balanced`, `eco`, `fast`, `safe`).
- `POST /routes/policy` → cambiar preset (`{"policy":"eco"}`) o enviar `weights` personalizados.
- Si no se envían `weights` en `/routes/plan_unified`, se usa el preset actual.

### Presets adicionales
- `storm`: riesgo alto, `limits: {risk_max:0.30, swh_max:3.5}`
- `survey`: eficiencia/regularidad
- `emergency`: retorno/urgencia, `limits: {risk_max:0.35}`

### Alerts Hook
- `POST /alerts/hook` con JSON de alerta (ej.: `{ "type":"sea_state", "swh":3.8 }`).
- **HMAC opcional**: header `X-Hub-Signature-256: sha256=<hexdigest>` usando `ALERTS_HOOK_SECRET`.
- Reglas: `sea_state.swh>=3.5 → storm`; `energy.soc<=15 → emergency` (<=30 → eco); `link.links=0|critical → safe`.
- `dry_run=true` para simular sin persistir.

### Alerts via NATS (opcional)
- Env vars: `NATS_URL`, `NATS_SUBJECTS=alerts.>`, `NATS_STREAM=ALERTS`, `NATS_DURABLE=api-gateway-alerts`.
- El Gateway crea stream/consumer si no existen y procesa mensajes JSON de alertas usando la misma lógica que `/alerts/hook`.
- Métricas: `alerts_msgs_total{src="nats|http"}`, `alerts_fail_total{reason}`.

**Métricas JetStream**: `alerts_pending{stream,durable}`, `alerts_lag_seconds{stream}`.

**Retries**: `alerts_retries_total{reason}` (parse, save, ack, otras excepciones).

### Proxy de salud de servicios
- `GET /svc/{name}/health` → reenvía al `/health` del servicio mapeado.
- Configuración: `SVC_HEALTH_URL__{NAME}="http://host:puerto/health"` o `SVC_HEALTH_MAP` (JSON `{name:url}`).
- Métrica: `svc_proxy_requests_total{service}`.
