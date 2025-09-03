
from typing import Dict, Any
from services.autopilot import safety

def apply_and_send(controls: Dict[str, Any], send_fn=None):
    safe = safety.apply_safety_map(controls or {})
    if send_fn:
        return send_fn(safe)
    # Default no-op: return the safe map to the caller
    return safe
