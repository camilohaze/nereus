# SMOKES — Verificación rápida por perfiles

> Objetivo: probar que la base v18.33.1 está operativa con **Core**, **HW (serial/i2c)**, **CAN**, **ROS2** y **QGIS nativo** sin tocar nombres ni puertos.
> Todos los comandos asumen `docker compose -f deploy/compose.prod.yml` (ajusta a `compose.dev.yml` si corresponde).

## 0) Preparación
```bash
# Asegúrate de tener .env con URLs y flags
cp -n .env.sample .env || true
# Revisa y ajusta: NATS_URL, MQTT_URL, TIMESERIES_URL, MPPT_*, GPS_*, I2C_BUS, CAN_IFACE, QGIS_ENABLE_NATIVE, SIM_ROS2_ENABLE
```

---

## 1) Core
```bash
docker compose -f deploy/compose.prod.yml --profile core up -d
# Health básicos (intenta puertos 80,8000,8080 dentro del contenedor)
docker compose -f deploy/compose.prod.yml exec service_api-gateway sh -lc 'for p in 80 8000 8080; do curl -fsS http://127.0.0.1:$p/health && exit 0; done; exit 1'
docker compose -f deploy/compose.prod.yml exec service_timeseriesd sh -lc 'for p in 80 8000 8080; do curl -fsS http://127.0.0.1:$p/health && exit 0; done; exit 1'

# Write + Query de timeseries (payload mínimo)
docker compose -f deploy/compose.prod.yml exec service_timeseriesd sh -lc '
for p in 80 8000 8080; do
  if curl -fsS -XPOST http://127.0.0.1:$p/ts/write -H "content-type: application/json" -d "{"metric":"smoke","value":1,"tags":{"test":"core"}}" >/dev/null; then
    curl -fsS -XPOST http://127.0.0.1:$p/ts/query -H "content-type: application/json" -d "{"metric":"smoke","limit":1}"; exit 0;
  fi
done; exit 1'
```

---

## 2) HW (Serial/I2C)
```bash
# Activa dispositivos físicos (perfil hw)
docker compose -f deploy/compose.prod.yml --profile core --profile hw up -d app_sensorsd service_telem-ingest

# Verifica mapeos
docker compose -f deploy/compose.prod.yml exec app_sensorsd ls -l /dev/ttyUSB0 /dev/ttyUSB1 /dev/i2c-1 || true

# Verifica deps de HW
docker compose -f deploy/compose.prod.yml exec app_sensorsd python - <<'PY'
import importlib, sys
mods=["serial","smbus2","gpiozero","minimalmodbus","can"]
missing=[m for m in mods if importlib.util.find_spec(m) is None]
print("MISSING:", missing); sys.exit(1 if missing else 0)
PY
```

---

## 3) CAN
> Si no tienes can real, usa vcan0 en host:
```bash
sudo modprobe vcan
sudo ip link add dev vcan0 type vcan
sudo ip link set up vcan0
docker compose -f deploy/compose.prod.yml --profile core --profile can up -d app_sensorsd
# Genera tráfico y observa
docker compose -f deploy/compose.prod.yml exec app_sensorsd sh -lc 'cangen vcan0 -g 10 & sleep 1; timeout 3s candump vcan0 || true'
```

---

## 4) ROS2 (Sim)
```bash
# Habilita instalación condicional y arranque del nodo mínimo
sed -i "s/^SIM_ROS2_ENABLE=.*/SIM_ROS2_ENABLE=1/" .env
docker compose -f deploy/compose.prod.yml build service_sim-orchestrator-ros2
docker compose -f deploy/compose.prod.yml --profile core --profile ros2 up -d service_sim-orchestrator-ros2
# Verifica proceso/heartbeat
docker compose -f deploy/compose.prod.yml logs -n 50 service_sim-orchestrator-ros2 | tail -n 50
```

---

## 5) QGIS nativo
> Requiere base con PyQGIS; si falta, Gateway caerá en fallback automático a `multi`.
```bash
# Solicitud de prueba vía Gateway (prueba puertos 80/8000/8080 dentro del contenedor)
docker compose -f deploy/compose.prod.yml exec service_api-gateway sh -lc '
req="{"origin":[-74.1,4.65],"dest":[-74.09,4.66],"obstacles":[]}";
for p in 80 8000 8080; do
  echo "POST /planner/qgis/route :$p" >&2
  curl -fsS -XPOST http://127.0.0.1:$p/planner/qgis/route -H "content-type: application/json" -d "$req" && exit 0;
done; exit 1'
```

---

## 6) Mensajería (NATS/MQTT) — humo
```bash
# NATS
docker compose -f deploy/compose.prod.yml exec service_api-gateway python - <<'PY'
import importlib; import sys
print("nats-py present:", importlib.util.find_spec("nats") is not None); sys.exit(0)
PY

# MQTT
docker compose -f deploy/compose.prod.yml exec service_telem-ingest python - <<'PY'
import importlib; import sys
print("paho-mqtt present:", importlib.util.find_spec("paho.mqtt.client") is not None); sys.exit(0)
PY
```

---

## 7) Limpieza
```bash
docker compose -f deploy/compose.prod.yml down
```
