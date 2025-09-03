
#!/usr/bin/env python3
import sys, json, hashlib, hmac, os, pathlib

def main(path, sign_secret=None):
    p = pathlib.Path(path)
    man = json.loads((p/"manifest.json").read_text(encoding="utf-8"))
    for f, sha in man["sha256"].items():
        h = hashlib.sha256((p/f).read_bytes()).hexdigest()
        if h != sha:
            print(f"[FAIL] sha256 mismatch: {f}")
            return 2
    print("[OK] sha256 manifest verified.")
    sigfile = p/"manifest.sig"
    if sign_secret and sigfile.exists():
        mbytes = (p/"manifest.json").read_bytes()
        sig = hmac.new(sign_secret.encode("utf-8"), mbytes, hashlib.sha256).hexdigest()
        if sig.strip() != sigfile.read_text(encoding="utf-8").strip():
            print("[FAIL] manifest.sig mismatch"); return 3
        print("[OK] manifest.sig verified.")
    else:
        print("[INFO] no signature verified (missing secret or sig).")
    return 0

if __name__ == "__main__":
    if len(sys.argv)<2:
        print("Usage: verify_artifacts.py <artifact_dir> [ARTIFACT_SIGN_SECRET]")
        sys.exit(1)
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv)>2 else None))
