from __future__ import annotations

from fastapi import APIRouter

from app.core.security import create_access_token, create_refresh_token

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/tg")
async def authenticate_via_telegram(payload: dict) -> dict:
    user_id = str(payload.get("tg_user_id", "0"))
    access = create_access_token(user_id)
    refresh = create_refresh_token(user_id)
    return {"access_token": access, "refresh_token": refresh}
