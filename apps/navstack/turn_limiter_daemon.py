from __future__ import annotations


import pathlib, json, time, math

RAW = pathlib.Path('data/runtime/heading_setpoint_raw.json')   # si existe, este es el input
IN  = pathlib.Path('data/runtime/heading_setpoint.json')       # si no hay RAW, tomamos este como input
OUT = pathlib.Path('data/runtime/heading_setpoint.json')       # salida (clamped) — mismo archivo
GAINS = pathlib.Path('data/runtime/gains_effective.json')

def _read_json(p: pathlib.Path):
    try: return json.loads(p.read_text(encoding='utf-8'))
    except Exception: return None

def _wrap_ang(rad):
    return (rad + math.pi)%(2*math.pi)-math.pi

def loop(dt=0.2):
    last_out = None
    last_t   = time.time()
    last_yaw = None
    while True:
        src = RAW if RAW.exists() else IN
        j = _read_json(src)
        g = _read_json(GAINS) or {}
        if j and 'yaw_sp_rad' in j:
            now = time.time()
            yaw_sp = float(j['yaw_sp_rad'])
            # límites
            rate = float(g.get('yaw_rate_limit_dps', 15.0)) * math.pi/180.0  # rad/s
            step = float(g.get('heading_step_limit_deg', 6.0)) * math.pi/180.0  # rad
            if last_out is None:
                out = yaw_sp
            else:
                # limitar cambio por step absoluto
                delta = _wrap_ang(yaw_sp - last_out)
                if abs(delta) > step:
                    yaw_sp = last_out + step * (1 if delta>0 else -1)
                # limitar por rate
                dt_eff = max(0.05, now - last_t)
                max_step = rate * dt_eff
                delta = _wrap_ang(yaw_sp - last_out)
                if abs(delta) > max_step:
                    yaw_sp = last_out + max_step * (1 if delta>0 else -1)
                out = _wrap_ang(yaw_sp)
            OUT.parent.mkdir(parents=True, exist_ok=True)
            OUT.write_text(json.dumps({'yaw_sp_rad': out, 'ts': now}, indent=2), encoding='utf-8')
            last_out = out; last_t = now
        time.sleep(dt)

if __name__ == '__main__':
    loop()
