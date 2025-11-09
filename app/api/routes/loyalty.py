from __future__ import annotations

from fastapi import APIRouter

from app.schemas.common import LoyaltyResponse

router = APIRouter(prefix="/loyalty", tags=["loyalty"])


@router.get("", response_model=LoyaltyResponse)
async def get_loyalty() -> LoyaltyResponse:
    return LoyaltyResponse(level=3, cashback_percent=5.0, recent_events=[{"type": "CASHBACK", "amount": 100}])
