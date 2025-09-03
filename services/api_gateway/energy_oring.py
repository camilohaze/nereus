
from fastapi import APIRouter, Body
from libs.energy.oring import choose_source
router = APIRouter(prefix="/energy", tags=["energy+"])
@router.post("/oring")
def oring(body: dict = Body(...)):
    return {"pick": choose_source(body.get("domain_cfg", {"priority":["solar","hydro","battery"]}), body.get("avail", {}))}
