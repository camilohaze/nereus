"""Nereus lib module: libs/comms/link_qos.py. Auto-added docstring to improve coverage."""

def adapt_qos(snr_db: float, retries: int)->dict:
    # política simple: alto SNR -> bitrate alto y paquete grande; con reintentos -> recortar
    if retries>3: return {"data_rate":"low", "packet": 50}
    if snr_db>10: return {"data_rate":"high", "packet": 300}
    if snr_db>3:  return {"data_rate":"mid",  "packet": 150}
    return {"data_rate":"low", "packet": 80}
