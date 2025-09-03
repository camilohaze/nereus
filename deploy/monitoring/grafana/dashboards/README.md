
# Dashboards Grafana — Nereus 15.x
Importa los JSON desde Grafana (Configuration → Dashboards → Import). 
Asegúrate de que Prometheus lee `/metrics` y que tu código publica gauges en `libs/logging/metrics.set_gauge(...)` para:
- forecast_wh, soc_24h
- cpa_nm, tcpa_h, dyn_reason
- dtn_bytes, dtn_savings_pct
- vib_band, acoustic_score
