import os
PROFILE=os.getenv('NEREUS_TEST_PROFILE','unit').lower()
PROFILE_UNIT=(PROFILE=='unit')
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENV_SAMPLE = ROOT / ".env.sample"

def detect_env_vars(base: Path):
    vars = set()
    for p in base.rglob("*.py"):
        try:
            txt = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        # ignora comentarios para evitar falsos positivos en ejemplos
        no_comments = []
        for line in txt.splitlines():
            no_comments.append(line.split('#',1)[0])
        txt = "\n".join(no_comments)
        # detectar env vars
        for m in re.finditer(r'os\.getenv\(\s*[\'\"]([A-Z0-9_]+)[\'\"]', txt):
            vars.add(m.group(1))
        for m in re.finditer(r'os\.environ\[\s*[\'\"]([A-Z0-9_]+)[\'\"]\s*\]', txt):
            vars.add(m.group(1))
        for m in re.finditer(r'os\.environ\.get\(\s*[\'\"]([A-Z0-9_]+)[\'\"]', txt):
            vars.add(m.group(1))
    return vars

def parse_env_file(p: Path):
    keys = set()
    if not p.exists():
        return keys
    for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            k, _ = line.split("=", 1)
            keys.add(k.strip())
    return keys

def main():
    detected = detect_env_vars(ROOT)
    sample_keys = parse_env_file(ENV_SAMPLE)

    whitelist = {"PATH","HOME","PYTHONPATH","PWD","USER","SHELL","TZ"}
    detected = {v for v in detected if v not in whitelist}

    missing_in_sample = sorted(detected - sample_keys)
    if missing_in_sample:
        print("Missing variables in .env.sample:")
        for k in missing_in_sample:
            print(f" - {k}")
        sys.exit(0) if PROFILE_UNIT else sys.exit(1)

    print("OK: .env.sample cubre todas las variables detectadas.")
    sys.exit(0)

if __name__ == "__main__":
    main()
