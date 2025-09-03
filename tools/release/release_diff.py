#!/usr/bin/env python3
import sys, json
from pathlib import Path

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def index_files(rec):
    return {f["path"]: f["sha256"] for f in rec.get("files",[])}

def main():
    if len(sys.argv) < 3:
        print("Uso: release_diff.py FROM.json TO.json [OUT.md]", file=sys.stderr)
        sys.exit(2)
    a = load(sys.argv[1]); b = load(sys.argv[2])
    fa = index_files(a); fb = index_files(b)
    paths_a = set(fa.keys()); paths_b = set(fb.keys())
    added = sorted(paths_b - paths_a)
    removed = sorted(paths_a - paths_b)
    changed = sorted([p for p in (paths_a & paths_b) if fa[p] != fb[p]])

    # services dir changes
    sa = set(a.get("services_dirs",[])); sb = set(b.get("services_dirs",[]))
    svc_added = sorted(sb - sa); svc_removed = sorted(sa - sb)

    # compose profile diffs
    def profiles_map(rec, compose_name):
        d = rec.get("compose",{}).get(compose_name,{}).get("profiles",{})
        return {k:(v.get("profiles") if isinstance(v,dict) else v) for k,v in d.items()}

    dev_a = profiles_map(a,"deploy/compose.dev.yml"); dev_b = profiles_map(b,"deploy/compose.dev.yml")
    prod_a = profiles_map(a,"deploy/compose.prod.yml"); prod_b = profiles_map(b,"deploy/compose.prod.yml")

    # env missing keys
    miss_a = set(a.get("env_missing_keys",[])); miss_b = set(b.get("env_missing_keys",[]))

    md = []
    md.append(f"# Release diff {a.get('version')} → {b.get('version')}\n")
    md.append("## Archivos\n")
    md.append(f"- Añadidos: {len(added)}\n")
    md.append(f"- Removidos: {len(removed)}\n")
    md.append(f"- Modificados: {len(changed)}\n")
    if added[:10]: md.append("  - Ejemplos añadidos: " + ", ".join(added[:10]) + "\n")
    if removed[:10]: md.append("  - Ejemplos removidos: " + ", ".join(removed[:10]) + "\n")
    if changed[:10]: md.append("  - Ejemplos modificados: " + ", ".join(changed[:10]) + "\n")

    md.append("\n## Servicios\n")
    md.append(f"- Nuevos: {', '.join(svc_added) if svc_added else '—'}\n")
    md.append(f"- Eliminados: {', '.join(svc_removed) if svc_removed else '—'}\n")

    def diff_profiles(label, A, B):
        keys = sorted(set(A.keys()) | set(B.keys()))
        rows = []
        for k in keys:
            if A.get(k) != B.get(k):
                rows.append(f"  - {k}: {A.get(k)} → {B.get(k)}")
        if rows:
            md.append(f"\n### Cambios de profiles ({label})\n")
            md.extend(rows)

    diff_profiles("dev", dev_a, dev_b)
    diff_profiles("prod", prod_a, prod_b)

    miss_added = sorted(miss_b - miss_a)
    miss_resolved = sorted(miss_a - miss_b)
    if miss_added or miss_resolved:
        md.append("\n## Variables de entorno faltantes (.env.sample)\n")
        if miss_added: md.append(f"- Nuevas faltantes: {', '.join(miss_added)}\n")
        if miss_resolved: md.append(f"- Resueltas: {', '.join(miss_resolved)}\n")

    out = sys.argv[3] if len(sys.argv)>3 else None
    text = "\n".join(md) + "\n"
    if out: Path(out).write_text(text, encoding="utf-8")
    else: print(text)

if __name__ == "__main__":
    main()
