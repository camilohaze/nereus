from __future__ import annotations


import json, time, pathlib, yaml

CFG = pathlib.Path('data/configs/adaptive_cruise.yaml')
OUT = pathlib.Path('data/runtime/v_target.json')
SOLAR = pathlib.Path('data/runtime/forecast_solar.json')  # opcional: {slots:[{t0,t1,irr:Wm2}], daily_gain_wh:...}
HGEN  = pathlib.Path('data/runtime/hydro_gain.json')      # opcional: {expected_wh: ...}
OCEAN = pathlib.Path('data/runtime/ocean_state.json')     # opcional: {swh_m: ...}

DEFAULT = {
  'slots': [
    {'t0':'05:00','t1':'08:00','v':1.2},
    {'t0':'08:00','t1':'16:00','v':1.6},
    {'t0':'16:00','t1':'19:00','v':1.3},
    {'t0':'19:00','t1':'23:00','v':1.0},
    {'t0':'23:00','t1':'05:00','v':0.8},
  ],
  'soc_min_night': 0.25
}

def _now_hm():
    lt = time.localtime()
    return lt.tm_hour*60 + lt.tm_min

def _hm_to_min(s: str)->int:
    h,m = s.split(':'); return int(h)*60+int(m)

def decide():
    cfg = DEFAULT
    if CFG.exists():
        try: cfg = yaml.safe_load(CFG.read_text(encoding='utf-8')) or DEFAULT
        except Exception: cfg = DEFAULT
    # slots base
    hm = _now_hm()
    v = cfg['slots'][-1]['v']
    for sl in cfg['slots']:
        if _hm_to_min(sl['t0']) <= hm < _hm_to_min(sl['t1']): v = sl['v']; break
    # Ajustar por forecast/HGEN si están disponibles (simple heurística)
    try:
        sol = json.loads(SOLAR.read_text(encoding='utf-8')) if SOLAR.exists() else {}
        hgen= json.loads(HGEN.read_text(encoding='utf-8')) if HGEN.exists() else {}
        daily = float(sol.get('daily_gain_wh', 0.0)) + float(hgen.get('expected_wh', 0.0))
        if daily < 200.0:  # baja captación
            v = max(0.8, v-0.2)
        elif daily > 600.0: # alta captación
            v = min(2.0, v+0.1)
    except Exception:
        pass
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({'v_target_kn': v, 'ts': time.time()}), encoding='utf-8')

if __name__ == '__main__':
    while True:
        decide(); time.sleep(60)
