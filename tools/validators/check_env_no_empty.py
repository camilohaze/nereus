import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def check(path: Path):
    bad = []
    for i, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
        s = line.strip()
        if not s or s.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=",1)
        v = v.strip()
        if v == "" or v == "''" or v == '""':
            bad.append((i, k.strip()))
    return bad

def main():
    env = ROOT / ".env"
    envs = ROOT / ".env.sample"
    problems = []
    for p in (env, envs):
        if not p.exists():
            continue
        bad = check(p)
        if bad:
            print(f"ERROR: empty values in {p.name}:")
            for (i,k) in bad:
                print(f" - line {i}: {k}")
            problems.append(p.name)
    if problems:
        sys.exit(1)
    print("OK: no empty values in .env / .env.sample")
    sys.exit(0)

if __name__ == "__main__":
    main()
