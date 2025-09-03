
from pydantic import BaseModel, Field
import os, pathlib
class Settings(BaseModel):
    ros2_url: str = Field(default=os.getenv("ROS2_URL", "http://sim-orchestrator-ros2:18025"))
    artifact_dir: str = Field(default=os.getenv("ARTIFACT_DIR", "data/artifacts"))
    artifact_store: str = Field(default=os.getenv("ARTIFACT_STORE","fs"))  # fs|s3
    s3_bucket: str | None = Field(default=os.getenv("S3_BUCKET"))
    s3_prefix: str = Field(default=os.getenv("S3_PREFIX","nereus/artifacts"))
    s3_region: str | None = Field(default=os.getenv("AWS_REGION"))
    s3_endpoint: str | None = Field(default=os.getenv("S3_ENDPOINT"))
    ocean_backend: str = Field(default=os.getenv("OCEAN_BACKEND", "csv"))  # csv|qgis
    api_key: str | None = Field(default=os.getenv("API_KEY"))
    cors_allow: str = Field(default=os.getenv("ALLOWED_ORIGINS", "*"))
    body_limit_bytes: int = Field(default=int(os.getenv("BODY_LIMIT_BYTES", "5242880")))
    max_concurrent_jobs: int = Field(default=int(os.getenv("MAX_CONCURRENT_JOBS", "3")))
    job_timeout_seconds: int = Field(default=int(os.getenv("JOB_TIMEOUT_SECONDS", "7200")))
    artifact_ttl_days: int = Field(default=int(os.getenv("ARTIFACT_TTL_DAYS", "0")))
    artifact_compress: bool = Field(default=os.getenv("ARTIFACT_COMPRESS", "true").lower() == "true")
    db_url: str = Field(default=os.getenv("DATABASE_URL", "sqlite:///./bridge.db"))
    otel_enabled: bool = Field(default=os.getenv("OTEL_ENABLED", "false").lower() == "true")
    rate_limit_rps: float = Field(default=float(os.getenv("RATE_LIMIT_RPS", "8.0")))
    rate_limit_burst: int = Field(default=int(os.getenv("RATE_LIMIT_BURST", "30")))
    idempotency_window_s: int = Field(default=int(os.getenv("IDEMPOTENCY_WINDOW_S", "3600")))
    strict_ready_qgis: bool = Field(default=os.getenv("STRICT_READY_QGIS", "true").lower() == "true")
    jwt_secret: str | None = Field(default=os.getenv("JWT_SECRET"))
    jwt_roles_required: str = Field(default=os.getenv("JWT_ROLES_REQUIRED",""))  # CSV of roles
    events_backend: str = Field(default=os.getenv("EVENTS_BACKEND","none"))  # none|kafka|nats
    kafka_bootstrap: str | None = Field(default=os.getenv("KAFKA_BOOTSTRAP"))
    nats_url: str | None = Field(default=os.getenv("NATS_URL"))
SETTINGS = Settings()
pathlib.Path(SETTINGS.artifact_dir).mkdir(parents=True, exist_ok=True)
