import yaml
from pathlib import Path

try:
    # Intentar usar el cliente de configuración central.  Si falla
    # (por ejemplo durante las pruebas), se ignora y se continúa
    # leyendo el YAML local como antes.
    from libs.config.client import get_config  # type: ignore
except Exception:
    get_config = None  # type: ignore

DEFAULTS = {
  "http":{"enabled":True,"host":"0.0.0.0","port":8084},
  "report":{"interval_sec":1},
  "nav":{"loiter_radius_nm":0.1,"rtb_speed_kn":3.0}
}
def load_config():
    """Load the Navstack configuration.

    Se intenta primero obtener la sección ``navstack`` desde el
    cliente de configuración central.  Si está disponible y devuelve
    datos, estos se combinan con los valores por defecto.  Si el
    cliente no está presente o no devuelve configuración, se lee el
    fichero ``data/configs/navstack.yml`` como antes.  Cualquier
    excepción durante la carga remota se ignora y se recurre al YAML.
    """
    # Intentar desde el store central
    if get_config is not None:
        try:
            cfg = get_config("navstack", DEFAULTS)  # type: ignore
            if cfg:
                merged = DEFAULTS.copy()
                for k, v in cfg.items():
                    if isinstance(v, dict) and isinstance(merged.get(k), dict):
                        tmp = merged[k].copy(); tmp.update(v); merged[k] = tmp
                    else:
                        merged[k] = v
                return merged
        except Exception:
            pass
    # Fallback local YAML
    p = Path("data/configs/navstack.yml")
    if not p.exists():
        return DEFAULTS
    try:
        d = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        cfg = DEFAULTS.copy()
        for k, v in d.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                x = cfg[k].copy(); x.update(v); cfg[k] = x
            else:
                cfg[k] = v
        return cfg
    except Exception:
        return DEFAULTS
