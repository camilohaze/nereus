from __future__ import annotations

from typing import List
from dataclasses import dataclass
import time

from .schemas import AlertEvent, ChannelsConfig
from .store import AlertStore, AlertRecord
from .notifiers.email import EmailNotifier
from .notifiers.slack import SlackNotifier
from .notifiers.webhook import WebhookNotifier
from .notifiers.nats import NatsNotifier
from .notifiers.mqtt import MqttNotifier

try:
    from prometheus_client import Counter, Histogram
except Exception:
    Counter = None
    Histogram = None

ALERTS_SENT = Counter("alerts_sent_total","Alertas enviadas",["channel"]) if Counter else None
ALERTS_DROPPED = Counter("alerts_dropped_total","Alertas descartadas",["reason"]) if Counter else None
ALERT_LATENCY = Histogram("alert_dispatch_latency_seconds","Latencia de envío", buckets=(0.05,0.1,0.2,0.5,1,2,5)) if Histogram else None

@dataclass
class Decision:
    send: bool
    reason: str
    channels: List[str]

class AlertEngine:
    def __init__(self, cfg: ChannelsConfig, store: AlertStore):
        self.cfg = cfg
        self.store = store
        self._email = EmailNotifier(cfg.email)
        self._slack = SlackNotifier(cfg.slack)
        self._webhook = WebhookNotifier(cfg.webhook)
        self._nats = NatsNotifier(cfg.nats)
        self._mqtt = MqttNotifier(cfg.mqtt)

    def evaluate(self, ev: AlertEvent) -> Decision:
        # Mutes
        for mr in self.cfg.mutes or []:
            if mr.matches(ev.labels, ev.ts or 0):
                if ALERTS_DROPPED: ALERTS_DROPPED.labels(reason="muted").inc()
                return Decision(False, "muted", [])
        # Throttle/dedup
        key = ev.dedup_key or ev.compute_dedup_key()
        rec = self.store.get(key)
        if rec and ev.throttle_s > 0:
            age_s = max(0, ((ev.ts or 0) - rec.last_sent_ts)/1000.0)
            if age_s < ev.throttle_s:
                if ALERTS_DROPPED: ALERTS_DROPPED.labels(reason="throttled").inc()
                return Decision(False, "throttled", [])
        return Decision(True, "ok", self._enabled_channels())

    def dispatch(self, ev: AlertEvent, decision: Decision, max_attempts:int=3) -> None:
        if not decision.send:
            return
        start = time.time()
        for ch in decision.channels:
            for attempt in range(1, max_attempts+1):
                try:
                    if ch == "email": self._email.send(ev)
                    elif ch == "slack": self._slack.send(ev)
                    elif ch == "webhook": self._webhook.send(ev)
                    elif ch == "nats": self._nats.send(ev)
                    elif ch == "mqtt": self._mqtt.send(ev)
                    else: continue
                    if ALERTS_SENT: ALERTS_SENT.labels(channel=ch).inc()
                    break
                except Exception:
                    time.sleep(min(2.0, 0.2* (2**(attempt-1))))
        if decision.channels:
            key = ev.dedup_key or ev.compute_dedup_key()
            self.store.set(key, AlertRecord(last_sent_ts=ev.ts or int(time.time()*1000)), ttl_s=max(1, ev.throttle_s or 0))
        if ALERT_LATENCY: ALERT_LATENCY.observe(time.time()-start)

    def _enabled_channels(self) -> List[str]:
        out = []
        if self.cfg.email.enabled: out.append("email")
        if self.cfg.slack.enabled: out.append("slack")
        if self.cfg.webhook.enabled: out.append("webhook")
        if self.cfg.nats.enabled: out.append("nats")
        if self.cfg.mqtt.enabled: out.append("mqtt")
        return out
