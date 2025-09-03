#!/usr/bin/env python3
import sys, re, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def parse_profiles(text: str):
    services = {}
    lines = text.splitlines()
    current = None
    for i,l in enumerate(lines):
        m = re.match(r'^\s{2}([a-zA-Z0-9._-]+):\s*$', l)
        if m:
            current = m.group(1)
            services[current] = None
        m2 = re.match(r'^\s{4}profiles\s*:\s*\[(.*?)\]\s*$', l)
        if m2 and current:
            vals = [v.strip().strip('"\'\'') for v in m2.group(1).split(',') if v.strip()]
            services[current] = vals
    return services

def main():
    dev = (ROOT/"deploy/compose.dev.yml").read_text(encoding="utf-8", errors="ignore")
    prod = (ROOT/"deploy/compose.prod.yml").read_text(encoding="utf-8", errors="ignore")
    d = parse_profiles(dev); p = parse_profiles(prod)
    ok = True
    # reglas
    for svc, profs in d.items():
        if not profs:
            print(f"[DEV] Servicio sin profile: {svc}")
            ok = False
    for svc, profs in p.items():
        if not profs:
            print(f"[PROD] Servicio sin profile: {svc}")
            ok = False
    # paridad
    keys = sorted(set(d.keys()) | set(p.keys()))
    for k in keys:
        if d.get(k) != p.get(k):
            print(f"[MISMATCH] {k}: dev={d.get(k)} prod={p.get(k)}")
            ok = False
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
