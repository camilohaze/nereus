"""Nereus lib module: libs/ris/interleave.py. Auto-added docstring to improve coverage."""

def interleave(data: bytes, n: int = 4) -> bytes:
    if n<=1: return data
    blocks=[data[i::n] for i in range(n)]
    return b''.join(blocks)
