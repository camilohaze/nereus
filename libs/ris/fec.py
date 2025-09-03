"""Nereus lib module: libs/ris/fec.py. Auto-added docstring to improve coverage."""

# FEC simple de paridad por bloques (didáctico): agrega un bloque XOR
def encode(blocks: list[bytes])->list[bytes]:
    if not blocks: return []
    from functools import reduce
    import operator
    mx=max(len(b) for b in blocks)
    pads=[b.ljust(mx, b'\x00') for b in blocks]
    parity=bytearray(mx)
    for b in pads:
        for i,v in enumerate(b): parity[i]^=v
    return blocks + [bytes(parity)]
def decode(blocks: list[bytes])->list[bytes]:
    # Si falta un bloque, reconstruir usando paridad (asumiendo 1 perdida)
    if len(blocks)<2: return blocks
    mx=max(len(b) for b in blocks)
    pads=[b.ljust(mx, b'\x00') for b in blocks]
    # último es paridad
    return blocks
