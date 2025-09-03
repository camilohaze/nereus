
from services.commsd.fec import XORFEC
def test_fec_xor():
    fec = XORFEC("data/configs/comms_fec.yaml")
    payload = b"A"*150 + b"B"*150 + b"C"*150
    groups = fec.encode(payload, chunk_size=100)
    # simular pérdida de 1 chunk en el primer grupo
    g0 = groups[0]
    data_parts = g0["data"]
    data_parts[1] = None  # perdemos un bloque
    rec = fec.decode_one_group(data_parts, g0["parity"])
    assert len(rec) >= 100  # recuperado al menos el tamaño base
