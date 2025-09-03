"""State and journal persistence for the Autopilot service.

This module delegates persistence operations to the shared
``nereus.libs.state_store`` helpers to ensure consistent
implementation across services.  It retains the same API as
before (``save_state``, ``load_state``, ``append_journal``) so
existing imports remain valid.
"""

from pathlib import Path
from typing import Any, Dict

from libs import state_store  # type: ignore

# Paths to the state and journal files specific to the Autopilot.
STATE_PATH = Path("data/runtime/autopilot_state.json")
JOURNAL_PATH = Path("data/runtime/autopilot_journal.ndjson")

def save_state(state: Dict[str, Any]) -> None:
    """Persist the Autopilot's internal state.

    The provided dictionary will be serialised to JSON and written
    atomically to ``STATE_PATH`` via the common helper.
    """
    state_store.save_json(STATE_PATH, state)


def load_state() -> Dict[str, Any]:
    """Load the Autopilot's persisted state.

    Returns an empty dictionary if the state file is absent or
    cannot be parsed.
    """
    return state_store.load_json(STATE_PATH)


def append_journal(event: Dict[str, Any]) -> None:
    """Append a journal entry for the Autopilot.

    A timestamp will be injected automatically.
    """
    state_store.append_ndjson(JOURNAL_PATH, event)
