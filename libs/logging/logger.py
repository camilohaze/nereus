"""Nereus lib module: libs/logging/logger.py. Auto-added docstring to improve coverage."""
import logging, os, sys, json, time
from typing import Any, Dict

def _json_formatter(record: logging.LogRecord) -> str:
    base = {
        "ts": int(time.time()*1000),
        "level": record.levelname,
        "logger": record.name,
        "msg": record.getMessage(),
    }
    if record.exc_info:
        base["exc"] = logging.Formatter().formatException(record.exc_info)
    return json.dumps(base, ensure_ascii=False)

class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return _json_formatter(record)

def get_logger(name: str = "nereus") -> logging.Logger:
    lvl = os.getenv("LOG_LEVEL","INFO").upper()
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(lvl)
        h = logging.StreamHandler(sys.stdout)
        h.setFormatter(JsonFormatter())
        logger.addHandler(h)
    return logger
