# Value of Information scoring (simple): higher when risk/energy/proximity metrics high
def score(pkt: dict)->float:
    s = 0.0
    s += 2.0 * float(pkt.get('risk',0))
    s += 1.5 * float(pkt.get('energy_low',0))
    s += 1.0 * float(pkt.get('traffic_close',0))
    return s
