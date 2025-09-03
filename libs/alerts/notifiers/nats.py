from __future__ import annotations

import asyncio, json, threading
from ..schemas import AlertEvent, ChannelNATS

class NatsNotifier:
    def __init__(self, cfg: ChannelNATS):
        self.cfg = cfg

    def _run(self, ev: AlertEvent):
        async def _pub():
            from nats.aio.client import Client as NATS
            nc = NATS()
            await nc.connect(servers=[self.cfg.url])
            await nc.publish(self.cfg.subject, json.dumps(ev.dict()).encode("utf-8"))
            await nc.drain()
        loop = asyncio.new_event_loop()
        loop.run_until_complete(_pub())

    def send(self, ev: AlertEvent) -> None:
        if not self.cfg.enabled:
            return
        t = threading.Thread(target=self._run, args=(ev,), daemon=True)
        t.start()
        t.join(timeout=3.0)
