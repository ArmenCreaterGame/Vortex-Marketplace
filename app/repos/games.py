from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.listings.models import Game


class GameRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_all(self) -> list[Game]:
        result = await self._session.execute(select(Game).order_by(Game.title))
        return list(result.scalars())

    async def get_by_code(self, code: str) -> Game | None:
        result = await self._session.execute(select(Game).where(Game.code == code))
        return result.scalar_one_or_none()

    async def get_by_id(self, game_id: int) -> Game | None:
        result = await self._session.execute(select(Game).where(Game.id == game_id))
        return result.scalar_one_or_none()
