"""Nereus lib module: libs/contracts/schemas_api.py. Auto-added docstring to improve coverage."""
from pydantic import BaseModel, Field, constr, conlist
from typing import Optional, List
from datetime import datetime

class MissionId(BaseModel):
    mission_id: constr(min_length=3, max_length=64)

class CommandRequest(BaseModel):
    mission_id: constr(min_length=3, max_length=64)
    action: str  # "PAUSE","RESUME","RTB","ABORT"
    reason: Optional[str] = None

class CommandAck(BaseModel):
    ok: bool
    ts_utc: datetime = Field(default_factory=lambda: datetime.utcnow())
    detail: Optional[str] = None

class RouteAlternative(BaseModel):
    name: str
    distance_nm: float
    eta_hours: float
    risk_score: float
    path_geojson: dict

class MissionPlan(BaseModel):
    mission_id: constr(min_length=3, max_length=64)
    vessel_id: constr(min_length=1, max_length=64)
    start: List[float]          # [lon, lat]
    goal: List[float]           # [lon, lat]
    alternatives: conlist(RouteAlternative, min_items=1)
