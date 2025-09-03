from __future__ import annotations

import requests
from ..schemas import AlertEvent, ChannelSlack

class SlackNotifier:
    def __init__(self, cfg: ChannelSlack):
        self.cfg = cfg

    def send(self, ev: AlertEvent) -> None:
        if not self.cfg.enabled or not self.cfg.webhook_url:
            return
        payload = {
            "text": f"*{ev.severity.upper()}* {ev.title}\n{ev.message}",
            "attachments": [{
                "fields": [
                    {"title": "source", "value": ev.source, "short": True},
                    {"title": "labels", "value": str(ev.labels), "short": False},
                ]
            }]
        }
        r = requests.post(self.cfg.webhook_url, json=payload, timeout=5)
        r.raise_for_status()
