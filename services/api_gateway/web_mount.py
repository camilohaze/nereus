import os, pathlib
from fastapi import APIRouter
from fastapi.staticfiles import StaticFiles

router = APIRouter()

# Dist de producción (si existe), sino fallback al fuente sin compilar
root_dist = pathlib.Path(os.environ.get("FRONTEND_DIST", "web/frontend/dist"))
root_dev  = pathlib.Path("web/frontend")

webroot = root_dist if root_dist.exists() else root_dev

# Sirve index.html como fallback (SPA)
router.mount("/", StaticFiles(directory=str(webroot), html=True, check_dir=False), name="web")


from fastapi.responses import JSONResponse

@router.get("/health/ui")
async def ui_health():
    import os, time
    dist_env = os.environ.get("FRONTEND_DIST", "web/frontend/dist")
    root_dist = pathlib.Path(dist_env)
    root_dev  = pathlib.Path("web/frontend")
    webroot = root_dist if root_dist.exists() else root_dev
    index = webroot / "index.html"
    ok = index.exists()
    payload = {
        "webroot": str(webroot.resolve() if webroot.exists() else webroot),
        "using_dist": webroot == root_dist,
        "index_exists": ok,
        "index_size": (index.stat().st_size if ok else 0),
        "index_mtime": (index.stat().st_mtime if ok else None),
        "build": "2025-08-22T08:15:25.442394Z"
    }
    return JSONResponse(payload, status_code=200 if ok else 503)
