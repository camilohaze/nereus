import os

def is_simulated() -> bool:
    return os.getenv("USE_SIMULATION", "false").lower() in ("1", "true", "yes")