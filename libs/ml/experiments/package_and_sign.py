from __future__ import annotations

"""Package and sign a model artifact (simple SHA256)."""
from pathlib import Path
import hashlib, json, time

def package_and_sign(model_path: str):
    p = Path(model_path)
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    manifest = {"path": str(p), "sha256": sha, "signed_at": int(time.time())}
    man_path = p.with_name("manifest.json")
    man_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return {"manifest": str(man_path), "sha256": sha}
