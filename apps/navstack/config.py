from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    NAV_RATE_LIMIT_RPS: float = Field(20.0)
    NAV_RATE_LIMIT_CAPACITY: int = Field(120)
    HTTP_TIMEOUT_SEC: float = Field(5.0)
