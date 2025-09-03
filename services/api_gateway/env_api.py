
from fastapi import APIRouter, Body
import pathlib, json, time

router = APIRouter(prefix="/env", tags=["environment"])
OCEAN = pathlib.Path('data/runtime/ocean_state.json')

@router.get("/sea_state")
def get_sea():
    if not OCEAN.exists(): return {'swh_m': None, 'ts': None}
    try: return json.loads(OCEAN.read_text(encoding='utf-8'))
    except Exception: return {'swh_m': None, 'ts': None}

@router.post("/sea_state")
def set_sea(body: dict = Body(...)):
    swh = body.get('swh_m')
    obj = {'swh_m': float(swh) if swh is not None else None, 'ts': time.time()}
    OCEAN.parent.mkdir(parents=True, exist_ok=True)
    OCEAN.write_text(json.dumps(obj), encoding='utf-8')
    return obj
