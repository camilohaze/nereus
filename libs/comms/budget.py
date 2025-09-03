from __future__ import annotations

"""Nereus lib module: libs/comms/budget.py. Auto-added docstring to improve coverage."""

import json, pathlib, time

CFG = pathlib.Path('data/configs/dtn_budget.yaml')
OUT = pathlib.Path('data/runtime/dtn_budget.json')

DEFAULT = {
  'channels': {
    'iridium': {'bps': 300, 'prio': 3},
    'lte': {'bps': 200_000, 'prio': 1},
    'lora': {'bps': 1000, 'prio': 2},
  },
  'value_weights': {'risk': 0.5, 'energy': 0.3, 'proximity': 0.2},
  'minute_quota': {'iridium': 1800, 'lora': 300, 'lte': 999999}
}

def compute(value_signals: dict):
    cfg = DEFAULT
    if CFG.exists():
        try: import yaml; cfg = yaml.safe_load(CFG.read_text(encoding='utf-8')) or DEFAULT
        except Exception: cfg = DEFAULT
    ch = cfg['channels']
    vw = cfg['value_weights']
    v = 0.0
    for k,w in vw.items():
        v += float(value_signals.get(k,0.0))*float(w)
    # cuota minuto: más cuota si alto valor
    quota = {}
    for name, meta in ch.items():
        base = cfg['minute_quota'].get(name, 0)
        # prio: 1 alta, 3 baja → factor
        fac = {1:1.4, 2:1.0, 3:0.7}.get(int(meta.get('prio',2)),1.0)
        quota[name] = int(base * (0.5 + 0.5*max(0.2, min(1.0, v))) * fac)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({'quota_minute': quota, 'v': v, 'ts': time.time()}), encoding='utf-8')
    return quota
