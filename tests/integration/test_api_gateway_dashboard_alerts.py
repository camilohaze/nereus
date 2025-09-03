from fastapi.testclient import TestClient
from services.api_gateway.main import app
from pathlib import Path
import json

def test_dashboard_and_alerts(tmp_path):
    # preparar runtime y alertas
    rt = Path("data/runtime"); rt.mkdir(parents=True, exist_ok=True)
    (rt/"controller_state.json").write_text(json.dumps({"fsm_state":"RUN"}), encoding="utf-8")
    al = Path("data/alerts"); al.mkdir(parents=True, exist_ok=True)
    (al/"test.jsonl").write_text('{"type":"energy","level":"warning"}\n{"type":"link","level":"info"}\n', encoding="utf-8")

    client = TestClient(app)
    r = client.get("/dashboard/summary")
    assert r.status_code == 200
    d = r.json()
    assert "energy" in d and "controller" in d and "geofence" in d

    r2 = client.get("/alerts")
    assert r2.status_code == 200
    j = r2.json()
    assert j["count"] >= 2
