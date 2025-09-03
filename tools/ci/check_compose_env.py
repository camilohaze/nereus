#!/usr/bin/env python3
import re, sys, pathlib, json

ROOT = pathlib.Path(__file__).resolve().parents[2]  # tools/ci -> repo root
env_sample = (ROOT/".env.sample").read_text(encoding="utf-8", errors="ignore")
env_keys = {ln.split("=",1)[0] for ln in env_sample.splitlines() if "=" in ln and not ln.strip().startswith("#")}

def read(p): return p.read_text(encoding="utf-8", errors="ignore")

def env_refs(text: str):
    return set(re.findall(r"\$\{([A-Z0-9_]+)(?::-[^}]*)?\}", text))

def pass_through_lines(text: str):
    out=[]
    lines = text.splitlines()
    for i,ln in enumerate(lines,1):
        if ln.startswith("    environment:"):
            # scan forward until indentation drops
            for j in range(i, min(i+200, len(lines))):
                ln2 = lines[j] if j < len(lines) else ""
                if re.match(r"^\s{4}[a-zA-Z]", ln2) or re.match(r"^\s{2}[a-zA-Z0-9._-]+:\s*$", ln2) or ln2.strip()=="":
                    break
                if re.match(r"^\s{6}[A-Z0-9_]+:\s*\"?\$\{[A-Z0-9_]+\}\"?\s*$", ln2):
                    out.append((j+1, ln2.strip()))
                if re.match(r"^\s{6}-\s*[A-Z0-9_]+=\\$\{[A-Z0-9_]+\}\s*$", ln2):
                    out.append((j+1, ln2.strip()))
    return out

def services_missing_env_file_dotenv(text: str):
    missing=[]
    for m in re.finditer(r"(?ms)^  ([a-zA-Z0-9._-]+):\n((?:^\s{4}.*\n)+)", text):
        name=m.group(1); block=m.group(2)
        if "env_file:" not in block or ".env" not in block:
            missing.append(name)
    return missing

violations=0

for compose in ["deploy/compose.dev.yml","deploy/compose.prod.yml"]:
    yml = read(ROOT/compose)
    refs = env_refs(yml)
    missing = refs - env_keys
    if missing:
        print(f"[FAIL] {compose}: variables referenciadas no están en .env.sample:", sorted(missing))
        violations+=1
    passthru = pass_through_lines(yml)
    if passthru:
        print(f"[FAIL] {compose}: environment contiene pass-through (FOO: ${FOO}); usa env_file + defaults si aplica.")
        for ln,txt in passthru[:20]:
            print(f"  L{ln}: {txt}")
        violations+=1
    no_envfile = services_missing_env_file_dotenv(yml)
    if no_envfile:
        print(f"[FAIL] {compose}: servicios sin env_file .env:", no_envfile)
        violations+=1
    else:
        print(f"[OK] {compose}: env_file .env presente en todos los servicios.")


# --- Paridad dev/prod y perfiles canónicos ---
def parse_services_and_profiles(yml):
    svcs = {}
    for m in re.finditer(r"(?ms)^  ([a-zA-Z0-9._-]+):\n((?:^\s{4}.*\n)+)", yml):
        name = m.group(1); body = m.group(2)
        pm = re.search(r"(?m)^\s{4}profiles:\s*\[(.*?)\]\s*$", body)
        profiles = []
        if pm:
            profiles = [x.strip() for x in pm.group(1).split(",") if x.strip()]
        svcs[name] = {"profiles": profiles, "body": body}
    return svcs

dev = read(ROOT/"deploy/compose.dev.yml")
prod = read(ROOT/"deploy/compose.prod.yml")
dev_svcs = parse_services_and_profiles(dev)
prod_svcs = parse_services_and_profiles(prod)

# 1) Misma lista de servicios
dev_names = set(dev_svcs.keys())
prod_names = set(prod_svcs.keys())
miss_in_dev = sorted(list(prod_names - dev_names))
miss_in_prod = sorted(list(dev_names - prod_names))
if miss_in_dev:
    print("[FAIL] compose.dev.yml carece servicios presentes en prod:", miss_in_dev)
    violations += 1
if miss_in_prod:
    print("[FAIL] compose.prod.yml carece servicios presentes en dev:", miss_in_prod)
    violations += 1


# Preferir lock JSON si existe; si no, usar MD
manifest_json_p = ROOT/"deploy/compose.PROFILES.lock.json"
manifest = {}
if manifest_json_p.exists():
    try:
        manifest = json.loads(manifest_json_p.read_text(encoding="utf-8", errors="ignore"))
    except Exception as e:
        print("[FAIL] compose.PROFILES.lock.json inválido:", e); violations += 1
else:
    manifest_p = ROOT/"deploy/compose.PROFILES.md"
    if manifest_p.exists():
        for ln in manifest_p.read_text(encoding="utf-8", errors="ignore").splitlines():
            if ln.startswith("| ") and not ln.startswith("|---"):
# parts = [x.strip() for x in ln.strip(\"|\").split(\"|\")]
  # FIXED: invalid char
                if len(parts) >= 2:
                    svc = parts[0].strip()
# profs = [p.strip() for p in parts[1].split(\",\") if p.strip() and p.strip() != \"(sin perfiles)\"]
  # FIXED: removed invalid char after line continuation
                    manifest[svc] = sorted(set(profs))
    else:
        print("[WARN] No se encontró compose.PROFILES.lock.json ni compose.PROFILES.md; se omite validación de perfiles canónicos.")
# Validar contra manifest (si cargó algo)
if manifest:
    for svc, canon in manifest.items():
        for env_name, svcs in [("dev", dev_svcs), ("prod", prod_svcs)]:
            if svc not in svcs:
                print(f"[FAIL] {env_name}: falta servicio {svc} que está en el manifiesto"); violations += 1; continue
# found = set(svcs[svc][\"profiles\"])
  # FIXED: unexpected char after \
            if found != set(canon):
# print(f\"[FAIL] {env_name}:{svc} perfiles no coinciden con manifiesto. esperado={sorted(canon)} encontrado={sorted(found)}\")
  # FIXED: invalid char after \
                violations += 1

manifest_p = ROOT/"deploy/compose.PROFILES.md"
if manifest_p.exists():
    manifest = {}
    for ln in manifest_p.read_text(encoding="utf-8", errors="ignore").splitlines():
        if ln.startswith("| ") and not ln.startswith("|---"):
            parts = [x.strip() for x in ln.strip("|").split("|")]
            if len(parts) >= 2:
                svc = parts[0].strip()
                profs = [p.strip() for p in parts[1].split(",") if p.strip() and p.strip() != "(sin perfiles)"]
                manifest[svc] = set(profs)
    for svc, canon in manifest.items():
        for env_name, svcs in [("dev", dev_svcs), ("prod", prod_svcs)]:
            if svc not in svcs: 
                print(f"[FAIL] {env_name}: falta servicio {svc} que está en el manifiesto"); violations += 1; continue
            found = set(svcs[svc]["profiles"])
            if found != canon:
                print(f"[FAIL] {env_name}:{svc} perfiles no coinciden con manifiesto. esperado={sorted(canon)} encontrado={sorted(found)}")
                violations += 1
else:
    print("[WARN] No se encontró deploy/compose.PROFILES.md; se omite validación de perfiles canónicos.")

if violations:
    print(f"\nResumen: {violations} violación(es).")
    sys.exit(1)
print("\nResumen: sin violaciones.")
