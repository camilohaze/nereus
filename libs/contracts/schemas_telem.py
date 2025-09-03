"""Nereus lib module: libs/contracts/schemas_telem.py. Auto-added docstring to improve coverage."""
from pydantic import BaseModel, Field, confloat, conint, constr
from typing import List, Optional, Dict, Any
from datetime import datetime

class TelemetryEvent(BaseModel):
    ts_utc: datetime = Field(default_factory=lambda: datetime.utcnow())
    mission_id: Optional[constr(min_length=3, max_length=64)] = None
    vessel_id: Optional[constr(min_length=1, max_length=64)] = None
    source: constr(min_length=2, max_length=64)
    data: Dict[str, Any]

class TelemetryBatch(BaseModel):
    items: List[TelemetryEvent]
