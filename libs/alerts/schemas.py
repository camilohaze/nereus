from __future__ import annotations

from pydantic import BaseModel, Field, validator, Extra
from typing import Dict, Any, List, Optional, Literal
import hashlib, json, time

class Severity:
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

SEVERITIES = {Severity.CRITICAL, Severity.HIGH, Severity.MEDIUM, Severity.LOW}

def now_ms() -> int:
    return int(time.time() * 1000)

class MuteRule(BaseModel):
    labels: Dict[str, str] = Field(default_factory=dict, description="Match labels exactos (AND)")
    start_ts: Optional[int] = Field(default=None, description="epoch ms (inicio ventana)")
    end_ts: Optional[int] = Field(default=None, description="epoch ms (fin ventana)")

    class Config:
        extra = Extra.forbid

    def matches(self, labels: Dict[str, str], ts: int) -> bool:
        for k, v in self.labels.items():
            if labels.get(k) != v:
                return False
        if self.start_ts is not None and ts < self.start_ts:
            return False
        if self.end_ts is not None and ts > self.end_ts:
            return False
        return True

class ChannelEmail(BaseModel):
    enabled: bool = False
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_tls: bool = True
    from_addr: str = ""
    to_addrs: List[str] = Field(default_factory=list)

class ChannelSlack(BaseModel):
    enabled: bool = False
    webhook_url: str = ""

class ChannelWebhook(BaseModel):
    enabled: bool = False
    url: str = ""
    headers: Dict[str, str] = Field(default_factory=dict)

class ChannelNATS(BaseModel):
    enabled: bool = False
    url: str = "nats://nats:4222"
    subject: str = "alerts.events"

class ChannelMQTT(BaseModel):
    enabled: bool = False
    host: str = "mqtt"
    port: int = 1883
    topic: str = "alerts/events"

class ChannelsConfig(BaseModel):
    email: ChannelEmail = ChannelEmail()
    slack: ChannelSlack = ChannelSlack()
    webhook: ChannelWebhook = ChannelWebhook()
    nats: ChannelNATS = ChannelNATS()
    mqtt: ChannelMQTT = ChannelMQTT()
    mutes: List[MuteRule] = Field(default_factory=list)
    schema_version: str = "1.0"

    @property
    def schema_hash(self) -> str:
        s = json.dumps(self.dict(), sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(s.encode("utf-8")).hexdigest()

class AlertEvent(BaseModel):
    id: Optional[str] = None
    ts: Optional[int] = Field(default=None, description="epoch ms")
    severity: Literal["critical","high","medium","low"] = "low"
    source: str = "unknown"
    title: str = ""
    message: str = ""
    labels: Dict[str, str] = Field(default_factory=dict)
    payload: Dict[str, Any] = Field(default_factory=dict)
    throttle_s: int = 0
    dedup_key: Optional[str] = None

    class Config:
        extra = Extra.allow

    @validator("ts", pre=True, always=True)
    def _ts_default(cls, v):
        return v if v is not None else now_ms()

    @validator("severity")
    def _valid_sev(cls, v):
        if v not in SEVERITIES:
            raise ValueError("invalid severity")
        return v

    def compute_dedup_key(self) -> str:
        base = json.dumps({
            "source": self.source,
            "title": self.title,
            "labels": self.labels
        }, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(base.encode("utf-8")).hexdigest()
