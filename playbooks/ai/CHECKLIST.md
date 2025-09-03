# CHECKLIST – IA/ML

## Componentes
- **libs/ai**: dataset (HTTP/PG), features (rolling window), model (RandomForest), registry (versionado y `current.txt`).
- **tools/nereus.py**: `ml:train` para entrenar y registrar modelos.
- **service_ai_inference**: FastAPI con `/v1/predict`, `/v1/state`, `/ready`, `/health`, `/metrics`, y subscripción opcional a NATS/MQTT.

## Flujo de entrenamiento
1. Configurar `.env`: `TIMESERIES_URL`, `TS_TABLE`, `MODEL_REGISTRY_DIR`.
2. Definir `data/configs/features.yml` (target/features/window_s).
3. Ejecutar:  
   ```bash
   python tools/nereus.py ml:train --name default --task classification --stream telemetry --features data/configs/features.yml
   ```
4. Resultado: `/models/default/<version>/model.pkl` + `card.json`, `current.txt` actualizado.

## Despliegue de inferencia
- Variables: `AI_MODEL_NAME`, `AI_MODEL_VERSION` (vacío → usa `current.txt`), `AI_SUBSCRIBE_NATS|MQTT` (0/1).
- API Key requerida si `API_KEY` está definida (ver `libs/security`). Rate limit en `/v1/predict`.

## Observabilidad
- Métricas de predicción: `ai_predictions_total{route}`.
- `/metrics` (Prometheus) y OTel opt-in (ver `libs/observability`).

## Notas
- Sin placeholders. Si no hay modelo, `/v1/predict` responde 503.
- Para clasificación, la respuesta incluye `proba` (si el modelo lo soporta).
