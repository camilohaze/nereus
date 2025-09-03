import os, asyncio
from contextlib import asynccontextmanager

# Simple NATS facade; replace with actual client if present in env
NATS_URL = os.getenv("NATS_URL","nats://service_nats:4222")

try:
    import nats
except Exception:
    nats = None

@asynccontextmanager
async def get_nats():
    if nats is None:
        raise RuntimeError("nats client not installed")
    nc = await nats.connect(servers=[NATS_URL])
    try:
        yield nc
    finally:
        await nc.drain()

async def npub(subject: str, data: bytes):
    async with get_nats() as nc:
        await nc.publish(subject, data)

async def nsub(subject: str, cb):
    async with get_nats() as nc:
        sid = await nc.subscribe(subject, cb=cb)
        try:
            while True:
                await asyncio.sleep(1)
        finally:
            await nc.unsubscribe(sid)
