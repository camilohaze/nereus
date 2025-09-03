import os, yaml
from pathlib import Path
from typing import Any, Dict

try:
    # Cliente de configuración central opcional.  Permite que la
    # configuración del controlador provenga de un almacén
    # unificado.  Si falla la importación, se recurre al YAML local.
    from libs.config.client import get_config  # type: ignore
except Exception:
    get_config = None  # type: ignore

DEFAULTS = {
  "mission": {"reserve_soc_pct": 20, "loiter_minutes_default": 15},
  "timeouts_sec": {"prelaunch": 120, "launch": 60, "cruise": 300, "loiter": 900, "rtb": 600},
  "retries": {"max_retries_per_state": 3, "backoff_initial_ms": 500, "backoff_factor": 2.0},
  "safety": {"max_payload_kg": 50, "max_depth_m": 20},
  "dependences": {"hysteresis_ok_needed": 2, "hysteresis_fail_needed": 3}
}

def load_config() -> Dict[str, Any]:
    """Load the mission controller configuration.

    Primero se intenta obtener la sección ``controller`` de un
    almacenamiento de configuración central, combinándola con
    ``DEFAULTS`` si se encuentra.  Si el cliente de configuración
    central no está disponible o no devuelve nada, se lee el
    archivo ``data/configs/controller.yml`` y se fusiona de forma
    superficial con los valores por defecto.  Las excepciones
    durante la carga remota se ignoran para no impedir el arranque.
    """
    # Central config
    if get_config is not None:
        try:
            cfg = get_config("controller", DEFAULTS)  # type: ignore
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
    # Fallback YAML
    path = Path("data/configs/controller.yml")
    if not path.exists():
        return DEFAULTS
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        cfg = DEFAULTS.copy()
        for k, v in data.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                x = cfg[k].copy(); x.update(v); cfg[k] = x
            else:
                cfg[k] = v
        return cfg
    except Exception:
        return DEFAULTS
