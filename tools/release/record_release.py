
#!/usr/bin/env python3
import os, sys, re, json, hashlib, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def sha256_bytes(b: bytes)->str:
    h=hashlib.sha256(); h.update(b); return h.hexdigest()

def read(p: Path)->str:
    try:
        return p.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""

def scan_tree(root: Path):
    files = []
    for dp,_,fn in os.walk(root):
        for f in fn:
            p = Path(dp)/f
            rel = p.relative_to(root).as_posix()
            try:
                data = p.read_bytes()
            except Exception:
                data = b""
            files.append({"path": rel, "sha256": sha256_bytes(data), "size": len(data)})
    files.sort(key=lambda x: x["path"])
    return files

def parse_env_sample(text: str):
    env = {}
    for line in text.splitlines():
        if not line or line.strip().startswith("#"): continue
        if "=" in line:
            k,v = line.split("=",1)
            env[k.strip()] = v.strip()
    return env

def find_env_usages_in_repo(root: Path):
    keys = set()
    for dp,_,fn in os.walk(root):
        for f in fn:
            if not f.endswith((".py",".ts",".tsx",".sh",".yml",".yaml",".ini",".toml",".json",".env",".md")):
                continue
            p = Path(dp)/f
            try:
                text = p.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            for m in re.finditer(r'os\.(?:getenv|environ\.get)\(\s*[\'"]([A-Z0-9_]+)[\'"]', text):
                keys.add(m.group(1))
    return sorted(keys)

def parse_compose_services_and_profiles(text: str):
    services = {}
    lines = text.splitlines()
    current = None
    for i,l in enumerate(lines):
        m = re.match(r'^\s{2}([a-zA-Z0-9._-]+):\s*$', l)
        if m:
            current = m.group(1)
            services[current] = {"profiles": None}
        m2 = re.match(r'^\s{4}profiles\s*:\s*\[(.*?)\]\s*$', l)
        if m2 and current:
            vals = [v.strip().strip('"\'') for v in m2.group(1).split(',') if v.strip()]
            services[current]["profiles"] = vals
        if re.match(r'^\s{4}profiles\s*:\s*$', l) and current:
            vals = []
            j = i+1
            while j < len(lines) and re.match(r'^\s{6}-\s*', lines[j]):
                vals.append(re.sub(r'^\s{6}-\s*','',lines[j]).strip().strip('"\''))
                j+=1
            services[current]["profiles"] = vals or None
    return services

def grep_placeholders_repo(root: Path):
    hits = []
    pats = [r"\bTODO\b", r"\bFIXME\b", r"\bPLACEHOLDER\b"]
    for dp,_,fn in os.walk(root):
        for f in fn:
            if not f.endswith((".py",".ts",".tsx",".sh",".yml",".yaml",".ini",".toml",".json",".md")):
                continue
            p = Path(dp)/f
            try:
                text = p.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            for pat in pats:
                for m in re.finditer(pat, text):
                    hits.append({"file": str(p.relative_to(root)), "pat": pat})
    return hits

def main():
    version = Path(ROOT/"VERSION").read_text(encoding="utf-8").strip()
    ts = int(time.time())
    files = scan_tree(ROOT)
    services_dirs = sorted([x.name for x in (ROOT/"services").iterdir() if x.is_dir()]) if (ROOT/"services").exists() else []
    compose = {}
    for fname in ["deploy/compose.dev.yml","deploy/compose.prod.yml"]:
        p = ROOT/fname
        compose[fname] = {"present": p.exists()}
        compose[fname]["profiles"] = parse_compose_services_and_profiles(read(p)) if p.exists() else {}
    env_sample = parse_env_sample(read(ROOT/".env.sample")) if (ROOT/".env.sample").exists() else {}
    env_usages = find_env_usages_in_repo(ROOT)
    missing_env_keys = sorted([k for k in env_usages if k not in env_sample])
    ratelimit = {}
    fp = ROOT/"data/configs/ratelimit.json"
    if fp.exists():
        try:
            import json
            ratelimit = json.loads(read(fp))
        except Exception:
            ratelimit = {}
    feature_flags = {}
    ff = ROOT/"data/configs/feature_flags.json"
    if ff.exists():
        try:
            import json
            feature_flags = json.loads(read(ff))
        except Exception:
            feature_flags = {}
    placeholders = grep_placeholders_repo(ROOT)
    rec = {
        "version": version,
        "timestamp_utc": ts,
        "files": files,
        "services_dirs": services_dirs,
        "compose": compose,
        "env_sample_keys": sorted(list(env_sample.keys())),
        "env_missing_keys": missing_env_keys,
        "ratelimit": ratelimit,
        "feature_flags": feature_flags,
        "placeholder_hits": placeholders,
    }
    outdir = ROOT/"RELEASES"
    outdir.mkdir(parents=True, exist_ok=True)
    out = outdir/f"{version}.json"
    out.write_text(json.dumps(rec, indent=2), encoding="utf-8")
    # update index
    idx = ROOT/"VERSIONS_INDEX.json"
    try:
        existing = json.loads(idx.read_text(encoding="utf-8"))
    except Exception:
        existing = {"versions":[]}
    existing["versions"] = sorted(set(existing.get("versions",[]) + [version]))
    idx.write_text(json.dumps(existing, indent=2), encoding="utf-8")
    print("Wrote", out)
    print("Updated", idx)

if __name__ == "__main__":
    main()
