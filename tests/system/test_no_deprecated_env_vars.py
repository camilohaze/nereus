from pathlib import Path
import subprocess, sys

def test_no_deprecated_env_vars():
    repo = Path(__file__).resolve().parents[2]
    script = repo / "tools" / "validators" / "check_env_deprecated.py"
    proc = subprocess.run([sys.executable, str(script)], cwd=str(repo), capture_output=True, text=True)
    if proc.returncode != 0:
        print("STDOUT:\n" + proc.stdout)
        print("STDERR:\n" + proc.stderr)
    assert proc.returncode == 0
