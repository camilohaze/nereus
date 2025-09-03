# Simple Caddy image without plugins. Uses built-in Prometheus metrics.
FROM caddy:2.7.6-alpine

# Copy Caddyfile and site (built frontend) if you serve static assets here
COPY web/frontend/Caddyfile /etc/caddy/Caddyfile
# If your build outputs to web/frontend/dist, uncomment next line:
# COPY web/frontend/dist/ /srv/

# Healthcheck (Caddy exposes /metrics via site; admin :2019 also has /metrics if enabled)
HEALTHCHECK --interval=10s --timeout=3s --retries=5 CMD wget -qO- http://localhost:2019/metrics || wget -qO- http://localhost:8080/metrics || exit 1
