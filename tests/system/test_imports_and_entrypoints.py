
import importlib, os, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]

APPS = ['__pycache__', 'controller', 'energyd', 'healthd', 'navstack', 'payloadd', 'sensorsd', 'vision_markersd']
SERVICES = ['ais', 'alerts', 'api_gateway', 'autopilot', 'commsd', 'dtn', 'forecast', 'geofence', 'hil', 'ia', 'observability', 'ota_update', 'replay', 'router_planner', 'sim_orchestrator', 'telem_ingest', 'timeseriesd']

def test_apps_have_main_and_importable():
    for name in APPS:
        p = ROOT / "apps" / name / "main.py"
        assert p.exists(), f"apps/{name}/main.py no encontrado"
        importlib.import_module(f"apps.{name}")

def test_services_have_main_and_importable():
    for name in SERVICES:
        p = ROOT / "services" / name / "main.py"
        assert p.exists(), f"services/{name}/main.py no encontrado"
        importlib.import_module(f"services.{name}")
