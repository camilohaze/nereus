"""State and journal persistence for the Navstack service.

This module wraps the common state persistence helpers defined in
``nereus.libs.state_store`` to save and load the Navstack's state and
append journal entries.  Keeping this thin wrapper here preserves
backwards compatibility with the existing import paths while
centralising the actual implementation in a shared library.
"""

from pathlib import Path
from typing import Any, Dict

from libs import state_store  # type: ignore

# Paths to the state and journal files specific to the Navstack.
STATE_PATH = Path("data/runtime/navstack_state.json")
JOURNAL_PATH = Path("data/runtime/navstack_journal.ndjson")

def save_state(state: Dict[str, Any]) -> None:
    """Persist the Navstack's internal state.

    The provided dictionary will be serialised to JSON and written
    atomically to ``STATE_PATH``.  A ``_ts`` timestamp will be
    injected automatically by the underlying helper.
    """
    state_store.save_json(STATE_PATH, state)


def load_state() -> Dict[str, Any]:
    """Load the Navstack's persisted state.

    Returns an empty dictionary if the state file is missing or
    malformed.
    """
    return state_store.load_json(STATE_PATH)


def append_journal(event: Dict[str, Any]) -> None:
    """Append a journal entry for the Navstack.

    The entry will be augmented with a ``_ts`` timestamp and
    appended as a newline-delimited JSON record to ``JOURNAL_PATH``.
    """
    state_store.append_ndjson(JOURNAL_PATH, event)
