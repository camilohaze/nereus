from __future__ import annotations

from typing import List, Dict, Any, Optional, Literal
from pydantic import BaseModel, Field, validator, root_validator, Extra
from enum import Enum
from .validation import ensure_epoch_ms, ensure_lat, ensure_lon, non_empty, compute_schema_hash

class TimeRange(BaseModel):
    start_ts: Optional[int] = Field(default=None, description="epoch ms")
    end_ts: Optional[int] = Field(default=None, description="epoch ms")

    @validator("start_ts", "end_ts")
    def _epoch(cls, v):
        return v if v is None else ensure_epoch_ms(v)

    @root_validator
    def _order(cls, values):
        s, e = values.get("start_ts"), values.get("end_ts")
        if s is not None and e is not None and s > e:
            raise ValueError("start_ts must be <= end_ts")
        return values

    @property
    def schema_hash(self) -> str:
        return compute_schema_hash(self.dict())

class Order(str, Enum):
    asc = "asc"
    desc = "desc"

class SeriesWriteItem(BaseModel):
    ts: Optional[int] = Field(default=None, description="epoch ms")
    class Config:
        extra = Extra.allow  # payload arbitraria

    @validator("ts", pre=True, always=True)
    def _epoch_opt(cls, v):
        return v if v is None else ensure_epoch_ms(int(v))

class SeriesWriteRequest(BaseModel):
    items: List[SeriesWriteItem] = Field(default_factory=list)

    @validator("items")
    def _non_empty(cls, v):
        non_empty(v)
        return v

    @property
    def schema_hash(self) -> str:
        return compute_schema_hash(self.dict())

class SeriesReadQuery(BaseModel):
    start: Optional[int] = Field(default=None, description="epoch ms")
    end: Optional[int] = Field(default=None, description="epoch ms")
    limit: int = Field(default=1000, ge=1, le=100000)
    order: Order = Field(default=Order.asc)

    @validator("start", "end")
    def _epoch(cls, v):
        return v if v is None else ensure_epoch_ms(int(v))

    @root_validator
    def _order(cls, values):
        s, e = values.get("start"), values.get("end")
        if s is not None and e is not None and s > e:
            raise ValueError("start must be <= end")
        return values

class TelemetryRecord(BaseModel):
    ts: int = Field(..., description="epoch ms")
    class Config:
        extra = Extra.allow

    @validator("ts")
    def _epoch(cls, v):
        return ensure_epoch_ms(int(v))

class Coordinate(BaseModel):
    lat: float
    lon: float
    alt: Optional[float] = None

    @validator("lat")
    def _lat(cls, v): return ensure_lat(v)

    @validator("lon")
    def _lon(cls, v): return ensure_lon(v)

class Waypoint(BaseModel):
    id: Optional[str] = Field(default=None, max_length=64)
    coord: Coordinate
    eta_ts: Optional[int] = Field(default=None, description="ETA epoch ms")
    hold_s: int = Field(default=0, ge=0)
    labels: Dict[str, str] = Field(default_factory=dict)

    @validator("eta_ts")
    def _eta(cls, v):
        return v if v is None else ensure_epoch_ms(int(v))

class Polygon(BaseModel):
    id: str = Field(..., max_length=64)
    priority: int = Field(default=100, ge=0, description="0 = máxima prioridad")
    ring: List[Coordinate] = Field(..., description="lista de coordenadas (cerradas o se cierran al evaluar)")
    holes: List[List[Coordinate]] = Field(default_factory=list)

    @validator("ring")
    def _ring_non_empty(cls, v):
        non_empty(v)
        return v

class PlannerConstraints(BaseModel):
    avoid_polygon_ids: List[str] = Field(default_factory=list)
    prefer_polygon_ids: List[str] = Field(default_factory=list)
    speed_kmh: Optional[float] = Field(default=None, ge=0, le=500)
    daylight_required: bool = Field(default=False, description="ventana solar obligatoria")
    tz: Optional[str] = Field(default=None, description="IANA TZ, opcional; auto-cálculo vive en libs/utils/tz.py")

class PlannerRequest(BaseModel):
    waypoints: List[Waypoint]
    polygons: List[Polygon] = Field(default_factory=list)
    constraints: PlannerConstraints = Field(default_factory=PlannerConstraints)
    schema_version: str = "1.0"

    @validator("waypoints")
    def _wps(cls, v):
        non_empty(v)
        if len(v) < 2:
            raise ValueError("waypoints must have at least origin and destination")
        return v

    @property
    def schema_hash(self) -> str:
        return compute_schema_hash(self.dict())
