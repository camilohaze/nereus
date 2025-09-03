import os, json, asyncio
from fastapi import FastAPI
from fastapi.testclient import TestClient
from services.api_gateway.routers import planner_proxy

def test_qgis_route_fallback_to_multi(monkeypatch):
    # Configurar base
    os.environ["PLANNER_URL"] = "http://router_planner:8000"

    # Mock de httpx.AsyncClient.post para simular fallo en QGIS y éxito en Multi
    class DummyResp:
        def __init__(self, status_code, json_data):
            self.status_code = status_code
            self._json = json_data
            self.text = json.dumps(json_data)
        def json(self):
            return self._json

    async def fake_post(url, path, payload):
        # QGIS falla, Multi responde OK
        if url.endswith("/qgis"):
            raise Exception("qgis down")
        else:
            return DummyResp(200, {"route":"ok"})

    monkeypatch.setattr(planner_proxy, "_post_json", fake_post)

    app = FastAPI()
    app.include_router(planner_proxy.router, prefix="/planner")
    client = TestClient(app)

    r = client.post("/planner/qgis/route", json={"a":1})
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["ok"] is True
    assert data["driver"].startswith("multi")
    assert data["route"]["route"] == "ok"
