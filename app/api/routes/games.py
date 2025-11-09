from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session
from app.repos.games import GameRepository
from app.schemas.common import GameSchema
from app.services.game_service import game_service

router = APIRouter(prefix="/games", tags=["games"])


@router.get("", response_model=list[GameSchema])
async def list_games(session: AsyncSession = Depends(get_db_session)) -> list[GameSchema]:
    games = await GameRepository(session).list_all()
    availability = game_service.availability(games)
    return [GameSchema(**availability_item.__dict__) for availability_item in availability]
