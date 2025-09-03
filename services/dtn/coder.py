
import gzip, lzma
def compress_payload(data: bytes, algo: str)->bytes:
    if algo == 'lzma':
        return lzma.compress(data, preset=6)
    if algo == 'gzip':
        return gzip.compress(data)
    return data
def effective_loss(loss: float, fec_level: int)->float:
    factor = 1.0 - (0.3 if fec_level==1 else (0.5 if fec_level>=2 else 0.0))
    return max(0.0, min(1.0, loss*factor))
