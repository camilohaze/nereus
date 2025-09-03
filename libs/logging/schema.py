"""Nereus lib module: libs/logging/schema.py. Auto-added docstring to improve coverage."""
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from enum import Enum

class SchemaVer(str, Enum):
    v1 = "1.0.0"
    v2 = "2.0.0"  # reserve for changes

class PVPanel(BaseModel):
    id: str
    watts: float
    wh_day: float

class HydroTurbine(BaseModel):
    id: str
    watts: float
    wh_day: float

class EnergySummary(BaseModel):
    schema: SchemaVer = SchemaVer.v1
    ts: int
    pv: Dict[str, object]
    hydro: Dict[str, object]
    soc: float

class NavState(BaseModel):
    schema: SchemaVer = SchemaVer.v1
    ts: int
    lat: float
    lon: float
    sog: float
    cog: float
    yaw: float
    mode: str
