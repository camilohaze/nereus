#!/usr/bin/env python3
import argparse, json, os, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def parse_requirements():
    reqs = {}
    for p in ROOT.rglob("requirements.txt"):
        reqs[str(p.relative_to(ROOT))] = [l.strip() for l in p.read_text(encoding="utf-8", errors="ignore").splitlines() if l.strip() and not l.strip().startswith("#")]
    return reqs

def parse_package_jsons():
    pkgs = {}
    for p in ROOT.rglob("package.json"):
        try:
            data = json.loads(p.read_text(encoding="utf-8", errors="ignore"))
        except Exception:
            continue
        pkgs[str(p.relative_to(ROOT))] = {
            "dependencies": data.get("dependencies",{}),
            "devDependencies": data.get("devDependencies",{})
        }
    return pkgs

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emit", help="ruta de salida del inventario de dependencias", default=None)
    ap.add_argument("--sbom-lite", help="ruta de salida de un SBOM ligero", default=None)
    args = ap.parse_args()

    reqs = parse_requirements()
    pkgs = parse_package_jsons()
    out = {"python_requirements": reqs, "node_packages": pkgs}
    if args.emit:
        Path(args.emit).write_text(json.dumps(out, indent=2), encoding="utf-8")
        print("Escrito deps inventario:", args.emit)
    if args.sbom_lite:
        Path(args.sbom_lite).write_text(json.dumps({"sbom_lite": out}, indent=2), encoding="utf-8")
        print("Escrito SBOM-lite:", args.sbom_lite)

if __name__ == "__main__":
    main()
