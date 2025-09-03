from __future__ import annotations


import json, pathlib, time, yaml

OCEAN = pathlib.Path('data/runtime/ocean_state.json')   # {swh_m, wind_kts, ts}
CFG   = pathlib.Path('data/configs/nav_profiles.yaml')
HYST  = pathlib.Path('data/runtime/sea_hyst.json')

def read_swh()->float|None:
    if not OCEAN.exists(): return None
    try:
        j = json.loads(OCEAN.read_text(encoding='utf-8'))
        return float(j.get('swh_m'))
    except Exception:
        return None

def _cfg():
    y = yaml.safe_load(CFG.read_text(encoding='utf-8')) if CFG.exists() else {}
    a = y.get('auto_swh') or {}
    en = bool(a.get('enabled', True))
    up = float(a.get('swh_up', 2.2))
    dn = float(a.get('swh_down', 1.8))
    return en, up, dn

def rough()->tuple[bool,str]:
    """Devuelve (is_rough, reason) con histéresis usando swh_up/swh_down."""
    en, up, dn = _cfg()
    if not en: return (False, 'swh_disabled')
    swh = read_swh()
    if swh is None: return (False, 'swh_unknown')
    prev = {}
    if HYST.exists():
        try: prev = json.loads(HYST.read_text(encoding='utf-8'))
        except Exception: prev = {}
    state = prev.get('state')  # 'rough'|'calm'|None
    # Histeresis
    if state == 'rough':
        is_rough = swh >= dn   # permanece rough hasta bajar de dn
    elif state == 'calm':
        is_rough = swh >= up   # sube a rough si supera up
    else:
        is_rough = swh >= up
    new_state = 'rough' if is_rough else 'calm'
    if new_state != state:
        HYST.parent.mkdir(parents=True, exist_ok=True)
        HYST.write_text(json.dumps({'state': new_state, 'swh': swh, 'ts': time.time()}), encoding='utf-8')
    return (is_rough, 'swh=%.2f'%swh)
