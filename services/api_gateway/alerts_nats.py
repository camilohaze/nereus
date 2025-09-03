import os, json, asyncio
from typing import Any, Dict
from libs.logging.metrics import Counter, set_gauge
from libs.planning.alerts_logic import decide_policy
from libs.planning.policy import save_policy

# Metrics
ALERTS_NATS = Counter("alerts_msgs_total", "Alerts messages", ["src"])
ALERTS_FAIL = Counter("alerts_fail_total", "Alerts failed", ["reason"])
ALERTS_RETRY = Counter("alerts_retries_total", "Alerts retries", ["reason"])

async def _run_nats():
    try:
        import nats
        from nats.js.api import ConsumerConfig, DeliverPolicy, StreamConfig
    except Exception:
        # nats not installed -> noop
        return

    nats_url = os.environ.get("NATS_URL")
    subjects = os.environ.get("NATS_SUBJECTS", "alerts.>")
    durable = os.environ.get("NATS_DURABLE", "api-gateway-alerts")
    stream = os.environ.get("NATS_STREAM", "ALERTS")

    if not nats_url:
        return

    nc = await nats.connect(nats_url)
    js = nc.jetstream()

    # Ensure stream exists (idempotent)
    try:
        await js.add_stream(StreamConfig(name=stream, subjects=[subjects]))
    except Exception:
        pass

    # Pull consumer (durable) on the stream
    try:
        await js.add_consumer(stream, ConsumerConfig(durable_name=durable, deliver_policy=DeliverPolicy.All))
    except Exception:
        pass

    sub = await js.pull_subscribe(subjects, durable=durable, stream=stream)

    import time
    last_metrics_ts = 0.0
    while True:
        try:
            msgs = await sub.fetch(10, timeout=1.0)
        except Exception:
            msgs = []
        for msg in msgs:
            try:
                data = json.loads(msg.data.decode("utf-8"))
                ALERTS_NATS.labels(src="nats").inc()
                sel = decide_policy(data)
                save_policy(sel)
                await msg.ack()
            except Exception as e:
                ALERTS_FAIL.labels(reason=type(e).__name__).inc()
                try:
                    await msg.nak()
                except Exception:
                    pass
        # Periodic JetStream gauges
        now = time.time()
        if now - last_metrics_ts > 2.0:
            try:
                ci = await js.consumer_info(stream, durable)
                pending = getattr(ci, 'num_pending', None)
                if pending is not None:
                    set_gauge('alerts_pending', float(pending), labels={'stream': stream, 'durable': durable})
            except Exception:
                pass
            try:
                si = await js.stream_info(stream)
                # Best-effort lag seconds from 'state' if available
                last_ts = None
                st = getattr(si, 'state', None)
                if st is not None:
                    last_ts = getattr(st, 'last_ts', None)
                if last_ts is not None:
                    # last_ts might be datetime; convert to seconds
                    try:
                        import datetime
                        if isinstance(last_ts, (float, int)):
                            lag = max(0.0, now - float(last_ts))
                        elif isinstance(last_ts, datetime.datetime):
                            lag = max(0.0, now - last_ts.timestamp())
                        else:
                            lag = 0.0
                    except Exception:
                        lag = 0.0
                    set_gauge('alerts_lag_seconds', float(lag), labels={'stream': stream})
            except Exception:
                pass
            last_metrics_ts = now
        await asyncio.sleep(0.2)

async def start_nats_listener(app=None):
    # Launch background task if NATS_URL present
    if not os.environ.get("NATS_URL"):
        return
    loop = asyncio.get_event_loop()
    loop.create_task(_run_nats())
