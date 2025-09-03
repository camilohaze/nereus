
import hashlib, collections

class LoopClosureDB:
    def __init__(self, window=200):
        self.window = int(window)
        self.db = collections.deque(maxlen=self.window)  # [(hash,count), ...]
    @staticmethod
    def bow_hash(descriptors: bytes) -> tuple[str,int]:
        # Hash simple de "palabras" visuales (bytes) + conteo
        h = hashlib.sha256(descriptors).hexdigest()
        return h, len(descriptors)
    @staticmethod
    def similarity(h1: str, h2: str, n1: int, n2: int) -> float:
        if h1 != h2: return 0.0
        # si hay colisión exacta de hash, medir saturación por tamaño relativo
        return min(n1, n2) / max(n1, n2)
    def add_and_query(self, descriptors: bytes, thr: float=0.75) -> float:
        h, n = self.bow_hash(descriptors)
        best = 0.0
        for (oh, on) in self.db:
            s = self.similarity(h, oh, n, on)
            if s > best: best = s
        self.db.append((h, n))
        return best
