from __future__ import annotations

import json
import paho.mqtt.client as mqtt
from ..schemas import AlertEvent, ChannelMQTT

class MqttNotifier:
    def __init__(self, cfg: ChannelMQTT):
        self.cfg = cfg

    def send(self, ev: AlertEvent) -> None:
        if not self.cfg.enabled:
            return
        payload = json.dumps(ev.dict())
        c = mqtt.Client()
        c.connect(self.cfg.host, self.cfg.port, 60)
        c.loop_start()
        c.publish(self.cfg.topic, payload, qos=0, retain=False)
        c.loop_stop()
        c.disconnect()
