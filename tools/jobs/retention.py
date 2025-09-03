#!/usr/bin/env python3
import os, sys, gzip, shutil, time
from pathlib import Path

ROOTS = [Path("runtime"), Path("logs")]
DAYS = int(os.getenv("RETENTION_DAYS","30"))

def older_than(p: Path, days: int) -> bool:
    return (time.time() - p.stat().st_mtime) > days*86400

def compress_file(p: Path):
    gz = p.with_suffix(p.suffix + ".gz")
    with open(p,"rb") as f_in, gzip.open(gz,"wb") as f_out:
        shutil.copyfileobj(f_in, f_out)
    p.unlink()

def main():
    for root in ROOTS:
        if not root.exists(): continue
        for p in root.rglob("*"):
            if p.is_file():
                if p.suffix in (".jsonl",".log") and older_than(p, DAYS):
                    compress_file(p)
    # rotate big files > 200MB regardless of age
    limit = 200*1024*1024
    for root in ROOTS:
        if not root.exists(): continue
        for p in root.rglob("*"):
            if p.is_file() and p.stat().st_size > limit and not p.suffix.endswith(".gz"):
                compress_file(p)

if __name__ == "__main__":
    main()
