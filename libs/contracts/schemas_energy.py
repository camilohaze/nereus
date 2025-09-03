"""Nereus lib module: libs/contracts/schemas_energy.py. Auto-added docstring to improve coverage."""
from pydantic import BaseModel, Field, confloat, conint
from datetime import datetime

class EnergySpec(BaseModel):
    capacity_wh: conint(gt=0) = 5000
    pv_count: conint(ge=0) = 6

class EnergyStatus(BaseModel):
    ts_utc: datetime = Field(default_factory=lambda: datetime.utcnow())
    soc_pct: confloat(ge=0, le=100) = 50.0
    power_in_w: confloat(ge=0) = 0.0
    power_out_w: confloat(ge=0) = 0.0
    pv_on: conint(ge=0) = 0
