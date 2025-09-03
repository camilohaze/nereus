
"""RIS API unificada.
Carga la implementación moderna (core_v2) y cae a core si no está disponible.
Exporta la clase RIS y funciones públicas necesarias.
"""
try:
        IMPL='core'
except Exception:  # pragma: no cover
    from .core import RIS
    IMPL='core'
__all__ = ["RIS", "IMPL"]



class RISHysteresis:
    """Histeresis sobre calidad: evita flapping al elegir fuente."""
    def __init__(self, enter=0.6, exit=0.5):
        self.enter= float(enter); self.exit=float(exit)
        self.active = None
    def choose(self, qualities):
        # qualities: dict {name:0..1}
        if self.active and qualities.get(self.active,0.0) >= self.exit:
            return self.active
        # elige mejor que cruce 'enter'
        cand = sorted(qualities.items(), key=lambda kv: kv[1], reverse=True)
        if cand and cand[0][1] >= self.enter:
            self.active = cand[0][0]
        else:
            self.active = cand[0][0] if cand else None
        return self.active

class RIS:
    """Redundancia Inteligente Secundaria: selecciona stream por calidad y latencia."""
    def __init__(self, hysteresis=None):
        self.hys = hysteresis or RISHysteresis()
    def select(self, streams):
        # streams: dict name -> {'snr':dB, 'rtt':ms, 'loss':0..1}
        q = {}
        for name, m in streams.items():
            snr = float(m.get('snr',10.0)); rtt = float(m.get('rtt',300)); loss=float(m.get('loss',0.1))
            # score 0..1: más SNR mejor, menor RTT y menor loss mejor
            s = (max(0.0, min(1.0, (snr/30.0))) * 0.5) + (max(0.0, min(1.0, (300.0/(rtt+1)))) * 0.3) + ((1.0-loss)*0.2)
            q[name]= s
        pick = self.hys.choose(q)
        return pick, q
