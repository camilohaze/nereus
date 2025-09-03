
import os
import yaml
from pathlib import Path

def load_config():
    config_file = Path(os.getenv("NEREUS_CONFIG", "config.yaml"))
    if config_file.exists():
        with open(config_file, "r") as f:
            return yaml.safe_load(f)
    return {
        "env": os.getenv("ENVIRONMENT", "development"),
        "log_level": os.getenv("LOG_LEVEL", "INFO"),
        "telemetry": {"enabled": os.getenv("TELEMETRY_ENABLED", "true") == "true"}
    }
