
from fastapi.testclient import TestClient
from services.ml_inference.main import app
def test_infer_validated_schema():
    c = TestClient(app)
    r = c.post("/infer_validated", json={"features":[1,2]})
    # may 503 if no active model, but schema must pass validation; 422 would be schema failure
    assert r.status_code in (200,503)
    r2 = c.post("/infer_validated", json={"no_features":[1,2]})
    assert r2.status_code==422
