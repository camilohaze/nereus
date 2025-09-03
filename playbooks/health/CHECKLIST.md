# CHECKLIST – libs/health

## Componentes
- **Heartbeat** con reloj monotónico (`time.monotonic()`), `touch()` y `age_ms()`.
- **Probes TCP** sin dependencias externas:
  - `probe_timeseries(url|TIMESERIES_URL)` → PG/HTTP: abre TCP al host/puerto derivado.
  - `probe_nats(url|NATS_URL)` → puerto por defecto 4222.
  - `probe_mqtt(host/port | MQTT_HOST/MQTT_PORT o MQTT_URL)` → 1883.
  - `probe_redis(url|REDIS_URL|CACHE_URL)` → 6379.
- **get_version()**: `VERSION` (env o archivo) + `GIT_COMMIT` (7 chars) si existe.

## Uso típico en servicios
```py
from libs.health.probes import Heartbeat, probe_timeseries, probe_nats, probe_mqtt, probe_redis, get_version
hb = Heartbeat()

@app.get("/ready")
def ready():
    age = hb.age_ms()
    return {
        "ready": (age is not None and age < 5000) and all(x in (None, True) for x in [
            probe_timeseries(), probe_nats(), probe_mqtt(), probe_redis()
        ]),
        "heartbeat_ms": age
    }
```

## Reglas
- Si la variable de entorno no está definida, el probe devuelve **None** (no falla la app por falta de integración opcional).
- Timeouts cortos (0.5s) para no bloquear readiness.
