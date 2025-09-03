
# ML Observability & Drift

- Endpoints:
  - `GET /metrics/ml` → p95/p99 de latencia de inferencia y ventana de conteo.
  - `GET /drift/status_live` → PSI y nivel calculados por job cada 30s.
- Canary:
  - `POST /models/canary` (`model_id`, `version`, `weight` 0..1)
  - `GET /models/canary`
  - `DELETE /models/canary`
- Explicabilidad e Incertidumbre:
  - `POST /infer_explain` → predicción + contribuciones (lineal).
  - `POST /infer_interval` → predicción + intervalo (95% por defecto).
