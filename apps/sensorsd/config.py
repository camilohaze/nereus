from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    SENSORS_RATE_LIMIT_RPS: float = Field(30.0)  # suele ser alta para ingestión
    SENSORS_RATE_LIMIT_CAPACITY: int = Field(200)
    HTTP_TIMEOUT_SEC: float = Field(5.0)
