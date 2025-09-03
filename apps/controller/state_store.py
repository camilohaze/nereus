from __future__ import annotations

"""
State persistence for the mission controller.

This module was originally implemented with custom atomic write logic. To
reduce duplication across services, it now delegates to the shared
``libs.state_store`` helpers for reading, writing and appending JSON
records. A timestamp (``_ts``) in milliseconds is added to each state
and journal entry to aid in diagnostics.
"""


import json
import time
from pathlib import Path
from typing import Any, Dict

from libs import state_store  # type: ignore

# Define the runtime file locations for the controller's state and journal.
STATE_PATH = Path("data/runtime/controller_state.json")
JOURNAL_PATH = Path("data/runtime/controller_journal.ndjson")

def save_state(state: Dict[str, Any]) -> None:
    """Persist the controller state to disk.

    A ``_ts`` field is injected with the current time in milliseconds
    before the object is written. The write is handled atomically by
    ``libs.state_store.save_json``.
    """
    # stamp the state with a millisecond timestamp
    state["_ts"] = int(time.time() * 1000)
    state_store.save_json(STATE_PATH, state)


def load_state() -> Dict[str, Any]:
    """Load the persisted controller state.

    Returns an empty dict if no state has been persisted. Any I/O
    errors are silently caught and result in an empty state being
    returned.
    """
    try:
        data = state_store.load_json(STATE_PATH)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def append_journal(event: Dict[str, Any]) -> None:
    """Append a journal entry for the controller.

    Each entry is timestamped (millisecond precision) and written
    through ``state_store.append_ndjson``, which handles file
    creation and atomic append semantics.
    """
    event["_ts"] = int(time.time() * 1000)
    state_store.append_ndjson(JOURNAL_PATH, event)
