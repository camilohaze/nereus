from .loader import load_model

def detect_environment(params: dict) -> str:
    # Heurística simple y extensible
    if params is None:
        return "costa"
    wh = params.get("wave_height")
    depth = params.get("depth")
    if isinstance(wh, (int, float)) and wh > 1.5:
        return "mar_abierto"
    if isinstance(depth, (int, float)) and depth < 20:
        return "río"
    return "costa"

def load_model_for_env(params: dict, task: str = "nav_policy"):
    env = detect_environment(params or {})
    model_name = f"{task}_{env}"
    try:
        return load_model(model_name), env
    except FileNotFoundError:
        # Fallback al modelo general de la tarea
        return load_model(task), "default"
