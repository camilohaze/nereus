
import json, os, collections

class LoopStore:
    def __init__(self, path: str, window: int = 200):
        self.path = path
        self.window = int(window)
        self.db = collections.deque(maxlen=self.window)

    def load(self):
        if os.path.exists(self.path):
            data = json.load(open(self.path,"r",encoding="utf-8"))
            self.db = collections.deque(data.get("items", []), maxlen=self.window)

    def append(self, h: str, n: int):
        self.db.append([h, int(n)])

    def best_similarity(self, h: str, n: int) -> float:
        best = 0.0
        for oh, on in self.db:
            if h == oh:
                s = min(n, on) / max(n, on)
                if s > best: best = s
        return best

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        json.dump({"items": list(self.db)}, open(self.path,"w",encoding="utf-8"), ensure_ascii=False, indent=2)
