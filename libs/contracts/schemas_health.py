"""Nereus lib module: libs/contracts/schemas_health.py. Auto-added docstring to improve coverage."""
from pydantic import BaseModel, Field, confloat
from datetime import datetime

class HealthSpec(BaseModel):
    temp_c_max: confloat(gt=0) = 60.0
    humidity_pct_max: confloat(gt=0) = 90.0
    vibration_g_max: confloat(gt=0) = 2.5

class HealthStatus(BaseModel):
    ts_utc: datetime = Field(default_factory=lambda: datetime.utcnow())
    temp_c: confloat(ge=-50, le=120) = 25.0
    humidity_pct: confloat(ge=0, le=100) = 40.0
    vibration_g: confloat(ge=0) = 0.1
    ok: int = 1
