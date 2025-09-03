from __future__ import annotations

import requests
from ..schemas import AlertEvent, ChannelWebhook

class WebhookNotifier:
    def __init__(self, cfg: ChannelWebhook):
        self.cfg = cfg

    def send(self, ev: AlertEvent) -> None:
        if not self.cfg.enabled or not self.cfg.url:
            return
        headers = {"Content-Type":"application/json"}
        headers.update(self.cfg.headers or {})
        payload = ev.dict()
        r = requests.post(self.cfg.url, json=payload, headers=headers, timeout=5)
        r.raise_for_status()
