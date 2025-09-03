from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    # Rate limiting defaults (can be overridden by env)
    CONTROLLER_RATE_LIMIT_RPS: float = Field(20.0, description="Max requests per second per client/API key")
    CONTROLLER_RATE_LIMIT_CAPACITY: int = Field(120, description="Bucket size per client/API key")
    HTTP_TIMEOUT_SEC: float = Field(5.0, description="Default HTTP timeout for upstream calls")
