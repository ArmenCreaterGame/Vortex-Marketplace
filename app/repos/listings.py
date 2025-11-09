from __future__ import annotations

from typing import Iterable

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.listings.models import Game, Listing


class ListingRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list(
        self,
        *,
        game_codes: Iterable[str] | None = None,
        categories: Iterable[str] | None = None,
        price_from: int | None = None,
        price_to: int | None = None,
    ) -> list[Listing]:
        query = select(Listing).options(selectinload(Listing.game)).order_by(Listing.created_at.desc())
        if game_codes:
            query = query.join(Listing.game).where(Game.code.in_(list(game_codes)))
        if categories:
            query = query.where(Listing.category.in_(list(categories)))
        if price_from is not None:
            query = query.where(Listing.price_minor >= price_from)
        if price_to is not None:
            query = query.where(Listing.price_minor <= price_to)
        result = await self._session.execute(query)
        return list(result.scalars().unique())

    async def create(self, listing: Listing) -> Listing:
        self._session.add(listing)
        await self._session.flush()
        await self._session.refresh(listing, attribute_names=["game"])
        return listing

    async def get(self, listing_id: int) -> Listing | None:
        result = await self._session.execute(
            select(Listing).options(selectinload(Listing.game)).where(Listing.id == listing_id)
        )
        return result.scalar_one_or_none()
