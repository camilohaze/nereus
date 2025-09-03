#!/usr/bin/env python3
import sys, yaml
from pathlib import Path

RULE_EXT = {"nats","mqtt","redis","prometheus","loki","grafana",
            "alertmanager","promtail","timeseriesdb","minio","qgis","caddy"}

def check(path: Path) -> int:
    bad = 0
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    svcs = (doc or {}).get("services", {})
    for name, spec in svcs.items():
        is_internal = name.startswith("app_") or name.startswith("service_")
        if name.startswith("service_"):
            suf = name[8:]
            if suf in RULE_EXT:
                nets = spec.get("networks", {})
                if isinstance(nets, dict) and "nereus" in nets:
                    aliases = (nets.get("nereus") or {}).get("aliases", [])
                    if suf not in (aliases or []):
                        print(f"[externals] '{name}' debe exponer alias canónico '{suf}' en network 'nereus'")
                        bad += 1
                else:
                    print(f"[externals] '{name}' debe estar en network 'nereus' con alias '{suf}'")
                    bad += 1
        if (not is_internal) and (name not in RULE_EXT):
            print(f"[internals] '{name}' no tiene prefijo app_/service_ y no es externo canónico")
            bad += 1
    return bad

if __name__ == "__main__":
    codes = [check(Path(p)) for p in ["deploy/compose.dev.yml","deploy/compose.prod.yml"] if Path(p).exists()]
    sys.exit(1 if any(codes) else 0)
