from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    PAYLOAD_RATE_LIMIT_RPS: float = Field(15.0)
    PAYLOAD_RATE_LIMIT_CAPACITY: int = Field(90)
    HTTP_TIMEOUT_SEC: float = Field(5.0)
