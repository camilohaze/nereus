"""Nereus lib module: libs/ml/prioritizer.py. Auto-added docstring to improve coverage."""
def value_of_information(packet) -> float:
    soc = packet.get("soc", 1.0)
    risk = packet.get("risk", 0.0)
    contacts = packet.get("contacts_near", 0)
    return (1.0 - soc)*2.0 + risk*3.0 + min(contacts,5)*0.5

def dtn_priority(packet) -> str:
    s = value_of_information(packet)
    return "high" if s > 2.5 else ("medium" if s > 1.0 else "low")
