"""State persistence for the health daemon.

This module uses the shared ``libs.state_store`` functions to handle
atomic writes and journal appends, avoiding code duplication.
"""

from pathlib import Path
from typing import Any, Dict

from libs import state_store  # type: ignore

STATE_PATH = Path("data/runtime/healthd_state.json")
JOURNAL_PATH = Path("data/runtime/healthd_journal.ndjson")

def save_state(state: Dict[str, Any]) -> None:
    """Persist the health daemon's state."""
    state_store.save_json(STATE_PATH, state)


def load_state() -> Dict[str, Any]:
    """Load the persisted state or return an empty dict."""
    return state_store.load_json(STATE_PATH)


def append_journal(event: Dict[str, Any]) -> None:
    """Append a journal record for the health daemon."""
    state_store.append_ndjson(JOURNAL_PATH, event)
