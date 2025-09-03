
import os, shutil
from services.ota.manager import OTAManager

def test_ota_stage_activate_validate():
    os.makedirs("tmp_artifacts", exist_ok=True)
    open("tmp_artifacts/file.txt","w").write("v1")
    m = OTAManager()
    r = m.stage("B", "tmp_artifacts")
    assert r["ok"]
    r2 = m.activate("B")
    assert r2["ok"] and r2["pending_validation"]
    # simular validación OK (selfcheck por defecto suele ser ok=True)
    v = m.validate_post_boot()
    assert v.get("ok") is True
    shutil.rmtree("tmp_artifacts", ignore_errors=True)
