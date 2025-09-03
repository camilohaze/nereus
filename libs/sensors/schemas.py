from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional, Literal
from pydantic import BaseModel, Field, confloat, conint, validator

FixSrc = Literal["gps", "imu", "fused"]

def _utcnow() -> datetime:
    return datetime.now(timezone.utc)

class SensorFix(BaseModel):
    ts: datetime = Field(default_factory=_utcnow)
    lat: confloat(ge=-90, le=90)
    lon: confloat(ge=-180, le=180)
    sog_kn: Optional[confloat(ge=0, le=60)] = None
    cog_deg: Optional[confloat(ge=0, le=360)] = None
    hdg_deg: Optional[confloat(ge=0, le=360)] = None
    fix_quality: Optional[conint(ge=0, le=8)] = None
    num_sats: Optional[conint(ge=0, le=64)] = None
    hdop: Optional[confloat(ge=0, le=99)] = None
    alt_m: Optional[float] = None
    src: FixSrc = "gps"
    seq: Optional[int] = None

    class Config:
        extra = "ignore"

    @validator("ts", pre=True)
    def _ts_parse(cls, v):
        if isinstance(v, str):
            return datetime.fromisoformat(v.replace("Z", "+00:00"))
        return v
