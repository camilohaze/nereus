from __future__ import annotations

from enum import Enum, auto
from dataclasses import dataclass
from typing import Optional
from libs.safety.rules import can_launch, enforce_all, Enclavamientos, SafetyViolation
from libs.logging.logger import get_logger

logger = get_logger("controller")

class State(Enum):
    IDLE = auto()
    ARMED = auto()
    RUN = auto()
    ABORT = auto()

@dataclass
class Context:
    payload_weight_kg: float = 0.0
    target_depth_m: float = 0.0
    hatch_closed: bool = True
    seals_ok: bool = True
    battery_locked: bool = True

class ControllerFSM:
    def __init__(self):
        self.state = State.IDLE

    def tick(self, ctx: Context) -> State:
        """Avanza una transición simple según reglas de seguridad."""
        if self.state == State.IDLE:
            if can_launch(ctx.payload_weight_kg, ctx.target_depth_m,
                          ctx.hatch_closed, ctx.seals_ok, ctx.battery_locked):
                self.state = State.ARMED
            else:
                self.state = State.ABORT
        elif self.state == State.ARMED:
            self.state = State.RUN
        elif self.state == State.RUN:
            # permanecer en RUN mientras se cumplan enclavamientos
            try:
                enforce_all(ctx.payload_weight_kg, ctx.target_depth_m,
                            Enclavamientos(ctx.hatch_closed, ctx.seals_ok, ctx.battery_locked))
            except SafetyViolation:
                self.state = State.ABORT
        return self.state

def read_runtime_context() -> Context:
    import os
    return Context(
        payload_weight_kg=float(os.getenv("PAYLOAD_WEIGHT_KG", "0")),
        target_depth_m=float(os.getenv("TARGET_DEPTH_M", "0")),
        hatch_closed=os.getenv("HATCH_CLOSED", "1") == "1",
        seals_ok=os.getenv("SEALS_OK", "1") == "1",
        battery_locked=os.getenv("BATTERY_LOCKED", "1") == "1",
    )
