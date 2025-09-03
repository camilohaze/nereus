from __future__ import annotations

import os, asyncio, json, contextlib
from typing import Callable, Optional, Awaitable
from .envelope import Envelope

try:
    from nats.aio.client import Client as NATS
    from nats.aio.errors import ErrConnectionClosed, ErrTimeout, ErrNoServers
except Exception:  # pragma: no cover
    NATS = None

try:
    from prometheus_client import Counter, Gauge
except Exception:  # pragma: no cover
    Counter = None
    Gauge = None

PUB_TOTAL = Counter("messaging_published_total","Mensajes publicados",["broker","topic"]) if Counter else None
SUB_TOTAL = Counter("messaging_received_total","Mensajes recibidos",["broker","topic"]) if Counter else None
CONN_STATE = Gauge("messaging_connection_state","Estado conexion (1=up)",["broker"]) if Gauge else None

class NatsPub:
    def __init__(self, url: Optional[str] = None, subject_prefix: str = ""):
        if NATS is None:
            raise RuntimeError("nats-py no instalado")
        self.url = url or os.getenv("NATS_URL","nats://nats:4222")
        self.subject_prefix = subject_prefix.rstrip(".")
        self.nc: Optional[NATS] = None

    async def connect(self) -> None:
        self.nc = NATS()
        await self.nc.connect(servers=[self.url])
        if CONN_STATE: CONN_STATE.labels(broker="nats").set(1)

    async def close(self) -> None:
        if self.nc:
            with contextlib.suppress(Exception):
                await self.nc.drain()
            if CONN_STATE: CONN_STATE.labels(broker="nats").set(0)

    def _subj(self, topic: str) -> str:
        if self.subject_prefix:
            return f"{self.subject_prefix}.{topic}" if topic else self.subject_prefix
        return topic

    async def publish(self, topic: str, env: Envelope) -> None:
        assert self.nc is not None, "NATS no conectado"
        subj = self._subj(topic)
        await self.nc.publish(subj, env.to_bytes())
        if PUB_TOTAL: PUB_TOTAL.labels(broker="nats", topic=subj).inc()

class NatsSub:
    def __init__(self, url: Optional[str] = None, topic: str = "", queue: Optional[str] = None, subject_prefix: str = ""):
        if NATS is None:
            raise RuntimeError("nats-py no instalado")
        self.url = url or os.getenv("NATS_URL","nats://nats:4222")
        self.topic = topic
        self.queue = queue
        self.subject_prefix = subject_prefix.rstrip(".")
        self.nc: Optional[NATS] = None
        self._sid = None

    async def connect(self, on_message: Callable[[Envelope], Awaitable[None]]) -> None:
        self.nc = NATS()
        await self.nc.connect(servers=[self.url])
        if CONN_STATE: CONN_STATE.labels(broker="nats").set(1)
        subj = self._subj(self.topic)
        async def _handler(msg):
            try:
                env = Envelope.from_bytes(msg.data)
                if SUB_TOTAL: SUB_TOTAL.labels(broker="nats", topic=subj).inc()
                await on_message(env)
            except Exception:
                # swallow to avoid breaking subscription; add logging hook here if needed
                pass
        if self.queue:
            self._sid = await self.nc.subscribe(subj, queue=self.queue, cb=_handler)
        else:
            self._sid = await self.nc.subscribe(subj, cb=_handler)

    async def close(self) -> None:
        if self.nc:
            await self.nc.drain()
            if CONN_STATE: CONN_STATE.labels(broker="nats").set(0)

    def _subj(self, topic: str) -> str:
        if self.subject_prefix:
            return f"{self.subject_prefix}.{topic}" if topic else self.subject_prefix
        return topic
