from __future__ import annotations

from typing import Mapping, Any, Callable
from fastapi import HTTPException, status

def abac_check(subject: Mapping[str, Any], resource: Mapping[str, Any], action: str, policy: Callable[[Mapping[str,Any],Mapping[str,Any],str], bool]) -> None:
    try:
        ok = bool(policy(subject, resource, action))
    except Exception:
        ok = False
    if not ok:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="denied")
