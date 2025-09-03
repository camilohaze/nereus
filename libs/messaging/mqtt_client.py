from __future__ import annotations

import os, json, threading, time
from typing import Callable, Optional
from .envelope import Envelope

try:
    import paho.mqtt.client as mqtt
except Exception:  # pragma: no cover
    mqtt = None

try:
    from prometheus_client import Counter, Gauge
except Exception:  # pragma: no cover
    Counter = None
    Gauge = None

PUB_TOTAL = Counter("messaging_published_total","Mensajes publicados",["broker","topic"]) if Counter else None
SUB_TOTAL = Counter("messaging_received_total","Mensajes recibidos",["broker","topic"]) if Counter else None
CONN_STATE = Gauge("messaging_connection_state","Estado conexion (1=up)",["broker"]) if Gauge else None

class MqttPub:
    def __init__(self, host: Optional[str]=None, port: Optional[int]=None, topic_prefix: str=""):
        if mqtt is None:
            raise RuntimeError("paho-mqtt no instalado")
        self.host = host or os.getenv("MQTT_HOST","mqtt")
        self.port = int(port or int(os.getenv("MQTT_PORT","1883")))
        self.topic_prefix = topic_prefix.rstrip("/")
        self._c = mqtt.Client()
        self._connected = False
        self._c.on_connect = self._on_connect
        self._c.on_disconnect = self._on_disconnect
        self._loop_t: Optional[threading.Thread] = None

    def connect(self):
        self._c.connect(self.host, self.port, 60)
        self._c.loop_start()
        self._loop_t = threading.Thread(target=self._wait_connected, daemon=True)
        self._loop_t.start()

    def _wait_connected(self):
        # best-effort small wait
        for _ in range(50):
            time.sleep(0.1)

    def close(self):
        self._c.loop_stop()
        self._c.disconnect()

    def _on_connect(self, client, userdata, flags, rc):
        self._connected = True
        if CONN_STATE: CONN_STATE.labels(broker="mqtt").set(1)

    def _on_disconnect(self, client, userdata, rc):
        self._connected = False
        if CONN_STATE: CONN_STATE.labels(broker="mqtt").set(0)

    def _topic(self, topic: str) -> str:
        if self.topic_prefix:
            return f"{self.topic_prefix}/{topic}" if topic else self.topic_prefix
        return topic

    def publish(self, topic: str, env: Envelope, qos: int = 0, retain: bool = False):
        t = self._topic(topic)
        self._c.publish(t, env.to_bytes(), qos=qos, retain=retain)
        if PUB_TOTAL: PUB_TOTAL.labels(broker="mqtt", topic=t).inc()

class MqttSub:
    def __init__(self, host: Optional[str]=None, port: Optional[int]=None, topic: str="", topic_prefix: str=""):
        if mqtt is None:
            raise RuntimeError("paho-mqtt no instalado")
        self.host = host or os.getenv("MQTT_HOST","mqtt")
        self.port = int(port or int(os.getenv("MQTT_PORT","1883")))
        self.topic = topic
        self.topic_prefix = topic_prefix.rstrip("/")
        self._c = mqtt.Client()
        self._c.on_connect = self._on_connect
        self._c.on_disconnect = self._on_disconnect
        self._c.on_message = self._on_message
        self._on_env: Optional[Callable[[Envelope], None]] = None

    def connect(self, on_message: Callable[[Envelope], None]):
        self._on_env = on_message
        self._c.connect(self.host, self.port, 60)
        self._c.loop_start()

    def close(self):
        self._c.loop_stop()
        self._c.disconnect()

    def _on_connect(self, client, userdata, flags, rc):
        if CONN_STATE: CONN_STATE.labels(broker="mqtt").set(1)
        t = self._topic(self.topic)
        self._c.subscribe(t, qos=0)

    def _on_disconnect(self, client, userdata, rc):
        if CONN_STATE: CONN_STATE.labels(broker="mqtt").set(0)

    def _on_message(self, client, userdata, msg):
        try:
            env = Envelope.from_bytes(msg.payload)
            if SUB_TOTAL: SUB_TOTAL.labels(broker="mqtt", topic=msg.topic).inc()
            if self._on_env:
                self._on_env(env)
        except Exception:
            pass

    def _topic(self, topic: str) -> str:
        if self.topic_prefix:
            return f"{self.topic_prefix}/{topic}" if topic else self.topic_prefix
        return topic
