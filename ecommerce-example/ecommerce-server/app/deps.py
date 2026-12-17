from fastapi import Depends, HTTPException, Request

from .database import get_db
from .security import decode_token


def get_current_user(request: Request, db=Depends(get_db)) -> dict:
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="未登录或 token 缺失")
    payload = decode_token(auth.removeprefix("Bearer ").strip())
    if payload is None:
        raise HTTPException(status_code=401, detail="token 无效或已过期")
    return {"id": int(payload["sub"]), "username": payload["username"]}
