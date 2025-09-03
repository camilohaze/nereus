"""Nereus lib module: libs/contracts/schemas_nav.py. Auto-added docstring to improve coverage."""
from pydantic import BaseModel, Field, confloat, conint
from typing import List, Optional, Tuple
from datetime import datetime

class Waypoint(BaseModel):
    lon: confloat(ge=-180, le=180)
    lat: confloat(ge=-90, le=90)
    speed_kn: confloat(gt=0) = 4.0

class MissionQueue(BaseModel):
    mission_id: str
    vessel_id: str
    waypoints: List[Waypoint] = []
    active_index: conint(ge=0) = 0

class Setpoint(BaseModel):
    heading_deg: confloat(ge=0, le=360)
    speed_kn: confloat(ge=0)
    depth_m: confloat(ge=0, le=20) = 0.0

class NavStatus(BaseModel):
    ts_utc: datetime = Field(default_factory=lambda: datetime.utcnow())
    active_wp: Optional[Waypoint] = None
    next_wp: Optional[Waypoint] = None
    setpoint: Optional[Setpoint] = None
    distance_to_wp_nm: confloat(ge=0) = 0.0
