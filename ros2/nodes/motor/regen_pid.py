
class PID:
    def __init__(self, kp, ki, kd, out_min=0.0, out_max=1.0):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.out_min, self.out_max = out_min, out_max
        self.i = 0.0; self._last_e = 0.0
    def step(self, target, value, dt=0.1):
        e = target - value
        self.i += e*dt
        d = (e - self._last_e)/dt if dt>0 else 0.0
        u = self.kp*e + self.ki*self.i + self.kd*d
        self._last_e = e
        return max(self.out_min, min(self.out_max, u))
