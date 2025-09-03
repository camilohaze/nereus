from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from pydantic import BaseModel
from datetime import datetime, timedelta
import jwt

router = APIRouter(prefix="/auth", tags=["auth"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")
import os
SECRET = os.getenv("JWT_SECRET", "dev-secret")
import json
USERS = json.loads(os.getenv("AUTH_USERS_JSON", "{}"))
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

@router.post("/token", response_model=Token)
def token(form_data: OAuth2PasswordRequestForm = Depends()):
    u = USERS.get(form_data.username)
    if not u or u["password"] != form_data.password:
        raise HTTPException(status_code=401, detail="invalid creds")
    claims = {"sub": form_data.username, "roles": u["roles"], "exp": datetime.utcnow()+timedelta(hours=8)}
    return {"access_token": jwt.encode(claims, SECRET, algorithm="HS256"), "token_type":"bearer"}
