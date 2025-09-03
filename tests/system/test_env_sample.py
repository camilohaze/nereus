import subprocess, sys, pathlib

def test_env_sample_covers_all_vars():
    repo = pathlib.Path(__file__).resolve().parents[2]
    script = repo / "tools" / "validators" / "check_env_sample.py"
    assert script.exists(), "check_env_sample.py no encontrado"
    proc = subprocess.run([sys.executable, str(script)], cwd=str(repo), capture_output=True, text=True)
    if proc.returncode != 0:
        print("STDOUT:\n" + proc.stdout)
        print("STDERR:\n" + proc.stderr)
    assert proc.returncode == 0, "El validador falló: ver salida arriba"
