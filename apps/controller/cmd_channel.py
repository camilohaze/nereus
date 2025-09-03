import os, json, time
from pathlib import Path
from typing import Optional

CMD_FILE = Path(os.getenv("CONTROLLER_CMD_FILE","data/runtime/controller_cmd.json"))
REDIS_URL = os.getenv("REDIS_URL")

def _read_file_cmd() -> Optional[dict]:
    if not CMD_FILE.exists():
        return None
    try:
        data = json.loads(CMD_FILE.read_text(encoding="utf-8"))
        CMD_FILE.unlink(missing_ok=True)
        return data
    except Exception:
        return None

def _read_redis_cmd() -> Optional[dict]:
    try:
        import redis  # optional dependency
    except Exception:
        return None
    try:
        r = redis.from_url(REDIS_URL)
        msg = r.lpop("nereus:controller:cmd")
        if not msg:
            return None
        if isinstance(msg, bytes):
            msg = msg.decode("utf-8","ignore")
        return json.loads(msg)
    except Exception:
        return None

def read_command() -> Optional[dict]:
    if REDIS_URL:
        cmd = _read_redis_cmd()
        if cmd:
            return cmd
    return _read_file_cmd()
