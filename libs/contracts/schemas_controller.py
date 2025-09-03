from __future__ import annotations

"""Placeholder definitions for controller-related contracts.

These classes are currently not used within the modified parts of
the Nereus codebase but are imported by ``libs/contracts/__init__.py``.
The original definitions were located in a now-removed module in the
legacy ``libs`` tree.  To maintain backwards compatibility and
prevent import errors, we provide minimal Pydantic models here.

At a later time, these definitions can be expanded or relocated as
needed when the controller subsystem is revisited.
"""


from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class ControllerEvent(BaseModel):
    """Basic event emitted by the mission controller.

    The ``event`` field identifies the type of event (e.g. ``"start"``,
    ``"pause"``, etc.).  The optional ``detail`` field may contain
    additional context as an arbitrary dictionary.
    """
    event: str
    detail: Optional[Dict[str, Any]] = None


class DependencyStatus(BaseModel):
    """Health status of a dependency as seen by the controller."""
    name: str
    ok: bool
    message: Optional[str] = None


class CommandMessage(BaseModel):
    """Command issued to the controller.

    The ``command`` field contains a verb such as ``"PAUSE"`` or
    ``"RESUME"``.  The optional ``payload`` may include
    command-specific parameters.
    """
    command: str
    payload: Optional[Dict[str, Any]] = None