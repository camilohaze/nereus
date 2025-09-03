"""Nereus lib module: libs/contracts/schemas.py. Auto-added docstring to improve coverage."""
from typing import List, Optional, Dict
from pydantic import BaseModel, Field, conlist, confloat, validator
from datetime import datetime

class Waypoint(BaseModel):
    lat: confloat(ge=-90, le=90)
    lon: confloat(ge=-180, le=180)
    eta_utc: Optional[datetime] = None  # estimada

class MissionPlan(BaseModel):
    mission_id: str
    vessel_id: str
    waypoints: conlist(Waypoint, min_items=1)
    objectives: Optional[List[str]] = None

class EnergyBudget(BaseModel):
    battery_capacity_wh: float = Field(..., gt=0)
    reserve_soc_pct: float = Field(..., ge=0, le=100)
    solar_input_w: float = Field(..., ge=0)

class PayloadSpec(BaseModel):
    max_weight_kg: float = Field(..., gt=0)
    description: Optional[str] = None

class SafetyLimits(BaseModel):
    max_depth_m: float = Field(..., gt=0)
    max_payload_kg: float = Field(..., gt=0)

class SensorReading(BaseModel):
    ts_utc: datetime
    sensor: str
    value: float
    unit: str
    meta: Optional[Dict[str, str]] = None

class TelemetryMessage(BaseModel):
    ts_utc: datetime
    position: Waypoint
    speed_kn: float = Field(..., ge=0)
    heading_deg: float = Field(..., ge=0, le=360)
    battery_soc_pct: float = Field(..., ge=0, le=100)

class AISMessage(BaseModel):
    mmsi: str
    lat: confloat(ge=-90, le=90)
    lon: confloat(ge=-180, le=180)
    sog_kn: float = Field(..., ge=0)
    cog_deg: float = Field(..., ge=0, le=360)
