from fastapi.testclient import TestClient

def _ok(app):
    c = TestClient(app)
    r = c.get("/metrics")
    assert r.status_code in (200, 204)

def test_metrics_controller():
    from apps.controller.main import app
    _ok(app)

def test_metrics_payloadd():
    from apps.payloadd.main import app
    _ok(app)

def test_metrics_vision_markersd():
    from apps.vision_markersd.main import app
    _ok(app)

def test_metrics_ml_inference():
    from services.ml_inference.main import app
    _ok(app)

def test_metrics_geofence():
    from services.geofence.main import app
    _ok(app)

def test_metrics_geofence_edit():
    from services.geofence_edit.main import app
    _ok(app)

def test_metrics_route_planner_qgis():
    from services.route_planner_qgis.main import app
    _ok(app)

def test_metrics_route_planner_multi():
    from services.route_planner_multi.main import app
    _ok(app)

def test_metrics_forecast():
    from services.forecast.main import app
    _ok(app)
