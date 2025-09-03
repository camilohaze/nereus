
import hashlib, pathlib, json, time

MODELS = pathlib.Path("data/models")
REG = pathlib.Path("data/models/registry.json")

def sha256(p: pathlib.Path)->str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def build_registry():
    MODELS.mkdir(parents=True, exist_ok=True)
    items=[]
    for f in MODELS.glob("**/*"):
        if f.is_file():
            items.append({"path": str(f.relative_to(MODELS)), "sha256": sha256(f), "size": f.stat().st_size, "ts": time.time()})
    REG.write_text(json.dumps({"ts": time.time(),"models": items}, indent=2), encoding="utf-8")
    return len(items)

if __name__ == "__main__":
    n = build_registry()
    print("indexed", n, "models")
