#!/usr/bin/env python3
import os, sys, zipfile, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def sha256_file(p: Path)->str:
    h = hashlib.sha256()
    with open(p,'rb') as fh:
        for chunk in iter(lambda: fh.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()

def main():
    version = Path(ROOT/"VERSION").read_text(encoding="utf-8").strip()
    dist = ROOT/"dist"
    dist.mkdir(parents=True, exist_ok=True)
    out = dist/f"Nereus-{version}.zip"
    if out.exists(): out.unlink()

    with zipfile.ZipFile(out,'w', zipfile.ZIP_DEFLATED) as z:
        for dp,_,fs in os.walk(ROOT):
            # Exclude VCS and dist itself
            if ".git" in dp: continue
            for f in fs:
                ap = Path(dp)/f
                rel = ap.relative_to(ROOT).as_posix()
                z.write(ap, rel)

    sums = dist/"SHA256SUMS.txt"
    with open(sums,'w', encoding='utf-8') as fh:
        fh.write(f"{sha256_file(out)}  {out.name}\n")

    print("Paquete:", out)
    print("SHA256SUMS:", sums)

if __name__ == "__main__":
    main()
