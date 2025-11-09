from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.domain.listings.models import Listing
from app.domain.orders.models import Order


class OrderRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, order: Order) -> Order:
        self._session.add(order)
        await self._session.flush()
        await self._session.refresh(order)
        return order

    async def get(self, order_id: int) -> Order | None:
        result = await self._session.execute(
            select(Order)
                .options(selectinload(Order.listing).selectinload(Listing.game))
                .where(Order.id == order_id)
        )
        return result.scalar_one_or_none()

    async def list_for_user(self, user_id: int) -> list[Order]:
        result = await self._session.execute(
            select(Order)
            .options(selectinload(Order.listing).selectinload(Listing.game))
            .where((Order.buyer_id == user_id) | (Order.seller_id == user_id))
            .order_by(Order.created_at.desc())
        )
        return list(result.scalars().unique())
