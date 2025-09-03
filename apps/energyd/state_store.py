"""State persistence for the energy daemon.

This module delegates state and journal operations to the shared
``libs.state_store`` utilities, providing a thin wrapper for
backwards compatibility.  The functions here behave identically to
their previous implementations but rely on a common atomic write
mechanism defined in ``libs.state_store``.
"""

from pathlib import Path
from typing import Any, Dict

from libs import state_store  # type: ignore

STATE_PATH = Path("data/runtime/energyd_state.json")
JOURNAL_PATH = Path("data/runtime/energyd_journal.ndjson")

def save_state(state: Dict[str, Any]) -> None:
    """Persist the energy daemon's state."""
    state_store.save_json(STATE_PATH, state)


def load_state() -> Dict[str, Any]:
    """Load the persisted state or return an empty dict."""
    return state_store.load_json(STATE_PATH)


def append_journal(event: Dict[str, Any]) -> None:
    """Append a journal record for the energy daemon."""
    state_store.append_ndjson(JOURNAL_PATH, event)
