
import yaml, os, math

CFG = "data/configs/comms_fec.yaml"

def _chunks(data: bytes, size: int):
    for i in range(0, len(data), size):
        yield data[i:i+size]

class XORFEC:
    def __init__(self, cfg_path=CFG):
        self.cfg = yaml.safe_load(open(cfg_path,"r",encoding="utf-8"))
        self.k = int(self.cfg.get("k",4)); self.r = int(self.cfg.get("r",1))

    def encode(self, payload: bytes, chunk_size=256):
        pieces = list(_chunks(payload, chunk_size))
        # agrupar de a k
        out_groups = []
        for i in range(0, len(pieces), self.k):
            group = pieces[i:i+self.k]
            parity = bytes([0])*len(group[0]) if group else b""
            # homogeneizar longitudes
            maxlen = max(len(x) for x in group) if group else 0
            group = [x.ljust(maxlen, b'\x00') for x in group]
            parity = bytearray(maxlen)
            for part in group:
                for j,b in enumerate(part):
                    parity[j] ^= b
            out_groups.append({"data": group, "parity": bytes(parity)})
        return out_groups

    def decode_one_group(self, data_parts: list, parity: bytes):
        # si falta a lo sumo 1 parte, reconstruimos por XOR
        if len([p for p in data_parts if p is None])==1:
            idx = data_parts.index(None)
            # calcular XOR de todos los presentes y la paridad
            maxlen = max(len(p) for p in data_parts if p is not None)
            acc = bytearray(parity.ljust(maxlen, b'\x00'))
            for j,part in enumerate(data_parts):
                if part is not None:
                    part = part.ljust(maxlen, b'\x00')
                    for t,b in enumerate(part):
                        acc[t] ^= b
            data_parts[idx] = bytes(acc)
        # compactar
        return b"".join(dp for dp in data_parts if dp is not None)

