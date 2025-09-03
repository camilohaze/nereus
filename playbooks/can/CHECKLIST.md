# CHECKLIST — SocketCAN (perfil `can`)

## Configuración
- [ ] `.env`: `CAN_IFACE` (p.ej., `can0` o `vcan0`), `VCAN_ENABLE` si usas interfaz virtual.
- [ ] `app_sensorsd` tiene `profiles: [can]` y `cap_add: [NET_ADMIN]` (ya aplicado).

## Host (opcional, interfaz virtual)
- [ ] `modprobe vcan`
- [ ] `ip link add dev vcan0 type vcan && ip link set up vcan0`

## Compose
- [ ] Levantar con `--profile can` (junto a `core` si aplica).
- [ ] Verificar logs de `app_sensorsd` (iface detectada, sin errores).

## Pruebas
- [ ] En host: `candump vcan0` recibe frames.
- [ ] Generar tráfico: `cangen vcan0 -g 5` y confirmarlo en logs.

## Observabilidad
- [ ] Contadores de frames/parsing en `/metrics` si el servicio los expone.
- [ ] Alertas por `no-frames` > N minutos (opcional).
