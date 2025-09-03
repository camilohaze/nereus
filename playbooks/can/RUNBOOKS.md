# RUNBOOK — SocketCAN (can0/vcan0)

> Objetivo: habilitar y validar CAN para `app_sensorsd` (perfil `can`). **No cambia nombres ni puertos.**

## A. Host con interfaz virtual (vcan0)
```bash
sudo modprobe vcan
sudo ip link add dev vcan0 type vcan
sudo ip link set up vcan0
```
Levantar servicios:
```bash
docker compose -f deploy/compose.prod.yml --profile core --profile can up -d
```
Probar tráfico (en host):
```bash
# requiere can-utils
candump vcan0 &
cangen vcan0 -g 5  # 5 ms
```

## B. Crear vcan0 dentro del contenedor (sin host net)
> Requiere `cap_add: [ NET_ADMIN ]` (ya aplicado a `app_sensorsd`).
```bash
docker compose exec app_sensorsd bash -lc '
  ip link add dev vcan0 type vcan || true
  ip link set up vcan0
  candump vcan0 &
  cangen vcan0 -g 10
'
```
Configurar interfaz real:
- En `.env`: `CAN_IFACE=can0`
- Asegurar que `can0` exista (host o contenedor) y esté `UP`.

## C. Diagnóstico rápido
- `ip -details link show vcan0|can0` (UP + NOARP)
- `candump <iface>` recibe frames
- Revisar logs `app_sensorsd` (parseo de frames OK)

## D. Limpieza
```bash
sudo ip link del vcan0 || true
```
