import threading, time

class EnergyRuntime:
    def __init__(self, interval_sec: float, on_tick):
        self.interval = interval_sec if interval_sec > 0 else 1.0
        self.on_tick = on_tick
        self._th = threading.Thread(target=self._loop, name="energyd_runtime", daemon=True)

    def start(self):
        if not self._th.is_alive():
            self._th.start()

    def _loop(self):
        while True:
            try:
                if self.on_tick:
                    self.on_tick()
            except Exception:
                pass
            time.sleep(self.interval)
