
#!/usr/bin/env python3
import sys, json, yaml

def extract_compose(path):
    y = yaml.safe_load(open(path,"r",encoding="utf-8")) or {}
    out = {"services": {}}
    for name, cfg in (y.get("services") or {}).items():
        out["services"][name] = {
            "ports": cfg.get("ports", []),
            "image": cfg.get("image"),
            "build": cfg.get("build"),
        }
    return out

def main():
    dev_cur  = extract_compose("deploy/compose.dev.yml")
    prod_cur = extract_compose("deploy/compose.prod.yml")
    dev_lock = json.load(open("ci/refs/compose.dev.lock.json","r",encoding="utf-8"))
    prod_lock= json.load(open("ci/refs/compose.prod.lock.json","r",encoding="utf-8"))
    ok = True
    if dev_cur != dev_lock:
        print("[CI][FAIL] compose.dev drift detectado", file=sys.stderr); ok=False
    if prod_cur != prod_lock:
        print("[CI][FAIL] compose.prod drift detectado", file=sys.stderr); ok=False
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
