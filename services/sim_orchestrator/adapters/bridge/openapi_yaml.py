
from fastapi import APIRouter
from fastapi.responses import Response
import yaml
deps = [Depends(lambda: True)]
if os.getenv('PROTECT_OPENAPI','false').lower()=='true':
    try:
        from .security import require_auth
        deps = [Depends(require_auth)]
    except Exception:
        pass
router = APIRouter(dependencies=deps)
@router.get("/openapi.yaml", include_in_schema=False)
def openapi_yaml():
    from .main import app
    schema = app.openapi()
    return Response(yaml.safe_dump(schema, sort_keys=False).encode("utf-8"),
                    media_type="application/yaml")
