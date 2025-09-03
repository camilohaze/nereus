
import threading
_LOCK = threading.RLock()
_STATE = {}

def get()->dict:
    with _LOCK:
        return dict(_STATE)

def set_from_autopilot(new_state: dict):
    """Único setter autorizado (autopiloto)."""
    with _LOCK:
        _STATE.update(new_state)

def read_only_update(partial: dict):
    """Para procesos que quieran anotar campos derivados locales (evitar sobrescribir campos críticos)."""
    with _LOCK:
        for k,v in partial.items():
            if k not in ('x','y','heading','speed_kn','soc','shed'):
                _STATE[k]=v
