from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    VISION_RATE_LIMIT_RPS: float = Field(10.0)  # procesamiento de imagen suele ser costoso
    VISION_RATE_LIMIT_CAPACITY: int = Field(60)
    HTTP_TIMEOUT_SEC: float = Field(5.0)
