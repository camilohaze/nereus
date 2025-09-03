from fastapi import APIRouter, Body, HTTPException
from pydantic import BaseModel
import yaml, pathlib

router = APIRouter(prefix="/speed_policy", tags=["speed-policy"])
CFG_P = pathlib.Path("data/configs/speed_policy.yaml")

class SpeedPolicy(BaseModel):
    min_kn: float = 0.8
    max_kn: float = 2.2
    night_kn: float = 1.1
    sea_state_penalty: float = 0.12

@router.get("", response_model=SpeedPolicy)
def get_policy():
    return SpeedPolicy(**yaml.safe_load(CFG_P.read_text(encoding="utf-8")))

@router.post("", response_model=SpeedPolicy)
def set_policy(body: SpeedPolicy):
    as_dict = body.dict()
    CFG_P.write_text(yaml.safe_dump(as_dict, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return body
