from __future__ import annotations

from typing import Iterable, Set
from fastapi import Depends, HTTPException, status, Header
from .apikey import get_api_key

class RoleChecker:
    def __init__(self, required: Iterable[str]):
        self.required: Set[str] = set(required)

    def __call__(self, x_roles: str | None = Header(default=None), api_key: str = Depends(get_api_key)) -> None:
        # Los roles se pasan en header X-Roles: "admin,ops"
        roles = set([r.strip() for r in (x_roles or "").split(",") if r.strip()])
        if not self.required.issubset(roles):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="forbidden")
        return None
