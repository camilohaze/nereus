from __future__ import annotations

"""Common utilities for persisting service state.

Many daemons within Nereus persist their internal state and
append-only journals to files under ``data/runtime``.  Historically
each service implemented its own copy of the atomic write logic.
This module centralises that functionality to reduce duplication
and improve consistency.  It exposes helper functions to save and
load JSON documents atomically and to append newline-delimited JSON
records.
"""


import json
import os
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, Iterable


def _atomic_write(path: Path, data: str) -> None:
    """Write ``data`` to ``path`` atomically.

    The file is written to a temporary file in the same directory
    before being moved into place.  Any existing file will be
    replaced.  Directories are created on demand.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".tmp_state_", text=True)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(data)
        os.replace(tmp, path)
    finally:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except Exception:
            pass


def save_json(path: Path, obj: Dict[str, Any]) -> None:
    """Serialise a dictionary to JSON and write it atomically to ``path``.

    A timestamp (``_ts``) in milliseconds is injected into the
    dictionary before writing to aid debugging and auditing.
    """
    obj = dict(obj)
    obj["_ts"] = int(time.time() * 1000)
    _atomic_write(path, json.dumps(obj, ensure_ascii=False))


def load_json(path: Path) -> Dict[str, Any]:
    """Load and parse a JSON file at ``path``.

    Returns an empty dictionary if the file does not exist or if
    parsing fails.
    """
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def append_ndjson(path: Path, record: Dict[str, Any]) -> None:
    """Append a dictionary as a newline-delimited JSON record to ``path``.

    Adds a timestamp ``_ts`` in milliseconds.  The directory is
    created if necessary.
    """
    record = dict(record)
    record["_ts"] = int(time.time() * 1000)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")