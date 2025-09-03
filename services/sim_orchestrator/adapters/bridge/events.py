
import os, asyncio, json
from .settings import SETTINGS
class EventEmitter:
    def __init__(self):
        self.backend=SETTINGS.events_backend
        self.kafka_bootstrap=SETTINGS.kafka_bootstrap
        self.nats_url=SETTINGS.nats_url
    async def _kafka(self, topic: str, payload: dict):
        from aiokafka import AIOKafkaProducer
        producer = AIOKafkaProducer(bootstrap_servers=self.kafka_bootstrap)
        await producer.start()
        try:
            await producer.send_and_wait(topic, json.dumps(payload).encode("utf-8"))
        finally:
            await producer.stop()
    async def _nats(self, subject: str, payload: dict):
        from nats.aio.client import Client as NATS
        nc = NATS(); await nc.connect(self.nats_url)
        await nc.publish(subject, json.dumps(payload).encode("utf-8")); await nc.drain()
    async def emit(self, kind: str, payload: dict):
        if self.backend=="kafka" and self.kafka_bootstrap: await self._kafka(f"nereus.{kind}", payload)
        elif self.backend=="nats" and self.nats_url: await self._nats(f"nereus.{kind}", payload)
        else: return
