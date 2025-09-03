import os, pathlib, re, shutil

OUT = pathlib.Path('/prom-rules/rules_ext.yml')
SRC_T = pathlib.Path('deploy/monitoring/alerts/rules.tmpl.yml')
BASE  = pathlib.Path('deploy/monitoring/alerts/rules.yml')  # base rules (ya existen)
OUT_BASE = pathlib.Path('/prom-rules/rules.yml')

def env_sub(s: str) -> str:
    # Replace ${VAR:-default} with environment or default
    def repl(m):
        expr = m.group(1)
        if ':-' in expr:
            var, d = expr.split(':-',1)
            return os.environ.get(var, d)
        return os.environ.get(expr, '')
    return re.sub(r'\$\{([^}]+)\}', repl, s)

def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    t = SRC_T.read_text(encoding='utf-8')
    t = env_sub(t)
    OUT.write_text(t, encoding='utf-8')
    # Copy base rules
    if BASE.exists():
        shutil.copyfile(BASE, OUT_BASE)
    print("Rendered:", OUT, "and copied base rules to", OUT_BASE)

if __name__ == '__main__':
    main()


# Also render recording rules template if present
REC_T = pathlib.Path('deploy/monitoring/alerts/recording.tmpl.yml')
REC_OUT = pathlib.Path('/prom-rules/recording_ext.yml')
if REC_T.exists():
    rec = REC_T.read_text(encoding='utf-8')
    rec = env_sub(rec)
    REC_OUT.write_text(rec, encoding='utf-8')
    print("Rendered recording rules to", REC_OUT)
