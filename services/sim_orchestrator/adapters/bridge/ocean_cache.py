
import os, time, hashlib, json, csv, pathlib
class OceanCache:
    def __init__(self, base: str="data/ocean_cache", ttl_s: int=3600):
        self.base=pathlib.Path(base); self.base.mkdir(parents=True, exist_ok=True)
        self.ttl=ttl_s
    def _key(self, path: str): 
        return hashlib.sha256(path.encode("utf-8")).hexdigest()[:16]
    def read_csv_header(self, path: str):
        k=self._key(path); meta=self.base/f"{k}.json"
        if meta.exists() and (time.time()-meta.stat().st_mtime)<self.ttl:
            return json.loads(meta.read_text(encoding="utf-8"))
        with open(path, newline='', encoding="utf-8") as f:
            rd=csv.reader(f); header=next(rd)
        meta.write_text(json.dumps({"header": header, "file": path}), encoding="utf-8")
        return {"header": header}
