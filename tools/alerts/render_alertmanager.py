import os, pathlib

def getenv(name: str, default: str = "") -> str:
    return os.environ.get(name, default)

def main():
    tmpl_path = pathlib.Path('deploy/monitoring/alertmanager/alertmanager.tmpl.yml')
    if not tmpl_path.exists():
        raise SystemExit("Template not found: " + str(tmpl_path))
    text = tmpl_path.read_text(encoding='utf-8')

    # Basic substitutions (safe no-ops if env not set)
    subs = {
        "${ALERT_WEBHOOK_URL:-http://alert-sink:8085/alert}": getenv("ALERT_WEBHOOK_URL", "http://alert-sink:8085/alert"),
        "${SMTP_ENABLED:-false}": getenv("SMTP_ENABLED", "false"),
        "${SLACK_ENABLED:-false}": getenv("SLACK_ENABLED", "false"),
    }
    for k,v in subs.items():
        text = text.replace(k, v)

    out = pathlib.Path('deploy/monitoring/alertmanager/alertmanager.yml')
    out.write_text(text, encoding='utf-8')
    print(str(out), out.stat().st_size)

if __name__ == "__main__":
    main()
