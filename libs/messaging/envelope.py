from __future__ import annotations

from typing import Any, Dict, Optional
from pydantic import BaseModel, Field
import time, uuid, hashlib, json

class Envelope(BaseModel):
    schema: str = Field(..., description="nombre lógico del esquema, p.ej. telemetry.v1")
    schema_version: str = Field(default="1.0")
    ts: int = Field(default_factory=lambda: int(time.time()*1000))
    trace_id: str = Field(default_factory=lambda: uuid.uuid4().hex)
    data: Dict[str, Any] = Field(default_factory=dict)

    def to_bytes(self) -> bytes:
        return self.json(ensure_ascii=False, sort_keys=True).encode("utf-8")

    @staticmethod
    def from_bytes(b: bytes) -> "Envelope":
        return Envelope.parse_raw(b)

    @property
    def hash(self) -> str:
        return hashlib.sha256(self.to_bytes()).hexdigest()
