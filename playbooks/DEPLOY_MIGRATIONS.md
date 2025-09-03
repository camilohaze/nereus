# Deploy migrations (18.19.0)

- Legacy services removed from Compose:
  - `ml_inference` → now an **alias DNS** to `api-gateway` container
  - `forecast` → **alias DNS** to `api-gateway`
  - `derived_metrics_exporter` → **alias DNS** to `timeseriesd`

No se cambiaron puertos. Los clientes que resolvían hostnames antiguos seguirán funcionando por alias en la red de Compose.
