from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional

class Settings(BaseSettings):
    REPORT_INTERVAL_SEC: float = Field(1.0, description="Loop interval seconds")
    ENERGYD_SOURCE: str = Field("file")
    ENERGYD_CACHE_TTL_SEC: int = Field(5)
    PV_COUNT: int = Field(6)
    PV_W_TOTAL: float = Field(0)
    LOAD_W_TOTAL: float = Field(150)
    TIMESERIES_URL: Optional[str] = None
    TIMESERIES_HEALTH_URL: Optional[str] = None
    HTTP_TIMEOUT_SEC: float = Field(5.0)

    class Config:
        extra = "ignore"
