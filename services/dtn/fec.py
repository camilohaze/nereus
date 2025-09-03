from typing import List

def _pad(b: bytes, n: int) -> bytes:
    if len(b)==n: return b
    if len(b)<n: return b + bytes(n-len(b))
    return b[:n]

def build_fec_burst(chunks: List[bytes]) -> List[bytes]:
    if not chunks: return []
    maxlen = max(len(c) for c in chunks)
    par = bytes([0])*maxlen
    for c in chunks:
        c = _pad(c, maxlen)
        par = bytes([x^y for x,y in zip(par, c)])
    return chunks + [par]

def recover_with_fec(received: List[bytes]) -> List[bytes]:
    # Si falta 1 chunk (None), lo recupera con XOR.
    miss = [i for i,c in enumerate(received) if c is None]
    if len(miss)!=1: return received
    maxlen = max(len(c) for c in received if c is not None)
    par = received[-1]
    rec = par
    for i,c in enumerate(received[:-1]):
        if i in miss: continue
        c = _pad(c, maxlen)
        rec = bytes([x^y for x,y in zip(rec, c)])
    received[miss[0]] = rec
    return received
