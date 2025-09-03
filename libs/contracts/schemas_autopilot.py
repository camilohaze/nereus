"""Nereus lib module: libs/contracts/schemas_autopilot.py. Auto-added docstring to improve coverage."""
from pydantic import BaseModel, Field, confloat
from datetime import datetime

class ActuatorCommand(BaseModel):
    throttle: confloat(ge=0, le=1) = 0.0
    rudder_deg: confloat(ge=-35, le=35) = 0.0
    depth_m: confloat(ge=0, le=20) = 0.0

class ModeAck(BaseModel):
    ok: bool
    detail: str = ""

class AutopilotStatus(BaseModel):
    ts_utc: datetime = Field(default_factory=lambda: datetime.utcnow())
    last_cmd: ActuatorCommand = ActuatorCommand()
    mode: str = "CRUISE"  # CRUISE/LOITER/RTB
    ready: bool = True
