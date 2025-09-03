from __future__ import annotations

"""Placeholder definitions for payload-related contracts.

These classes provide minimal structure for payload status and
specification objects.  They are defined here solely to satisfy
imports from ``libs/contracts/__init__.py`` and may not reflect
the complete semantics of the original system.  Developers can
extend these models as needed.
"""


from pydantic import BaseModel
from typing import Optional, Dict, Any

class PayloadStatus(BaseModel):
    """High-level status of a payload.

    Attributes:
        ok: True if the payload reports itself as operational.
        message: Optional diagnostic message or reason for a fault.
    """
    ok: bool
    message: Optional[str] = None


class EnclavamientosStatus(BaseModel):
    """Status of safety interlocks ("enclavamientos").

    Attributes:
        hatch_closed: True if the payload hatch or enclosure is
            securely closed.
        battery_connected: True if the payload battery is properly
            connected.
    """
    hatch_closed: bool = True
    battery_connected: bool = True


class PayloadSpec(BaseModel):
    """Specification of a payload.

    Attributes:
        name: Identifier of the payload (e.g. "camera", "sonar").
        version: Firmware or hardware version string.
        params: Optional free-form dictionary with payload-specific
            configuration parameters.
    """
    name: str
    version: Optional[str] = None
    params: Optional[Dict[str, Any]] = None