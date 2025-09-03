from fastapi.testclient import TestClient
from services.api_gateway.main import app
import json

def test_ws_energy_first_message():
    client = TestClient(app)
    with client.websocket_connect("/ws/energy") as ws:
        msg = ws.receive_text()
        data = json.loads(msg)
        assert isinstance(data, dict)
