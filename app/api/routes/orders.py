from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session
from app.core.errors import BusinessError, ErrorCode
from app.domain.orders.models import Order, OrderState
from app.repos.listings import ListingRepository
from app.repos.orders import OrderRepository
from app.schemas.common import OrderCreateSchema, OrderSchema
from app.services.game_service import game_service
from app.services.order_service import build_order_service

router = APIRouter(prefix="/orders", tags=["orders"])
order_service = build_order_service()


def _order_to_schema(order: Order) -> OrderSchema:
    return OrderSchema(
        id=order.id,
        listing_id=order.listing_id,
        buyer_id=order.buyer_id,
        seller_id=order.seller_id,
        price_minor=order.price_minor,
        fee_minor=order.fee_minor,
        state=order.state,
        evidence_links=list(order.evidence_links or []),
    )


@router.post("", response_model=OrderSchema, status_code=status.HTTP_201_CREATED)
async def create_order(
    payload: OrderCreateSchema,
    session: AsyncSession = Depends(get_db_session),
) -> OrderSchema:
    listings_repo = ListingRepository(session)
    listing = await listings_repo.get(payload.listing_id)
    if not listing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Listing not found")

    fee_breakdown = order_service.calculate_fees(listing.price_minor)
    order = Order(
        listing_id=listing.id,
        buyer_id=2,
        seller_id=listing.seller_id,
        price_minor=listing.price_minor,
        fee_minor=fee_breakdown.platform_fee_minor,
        state=OrderState.CREATED.value,
        evidence_links=[],
    )
    order.listing = listing
    await game_service.ensure_order_allowed(order)
    order = await OrderRepository(session).create(order)
    await session.commit()
    return _order_to_schema(order)


async def _get_order_or_404(session: AsyncSession, order_id: int) -> Order:
    order = await OrderRepository(session).get(order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return order


@router.post("/{order_id}/pay", response_model=OrderSchema)
async def pay_order(order_id: int, session: AsyncSession = Depends(get_db_session)) -> OrderSchema:
    order = await _get_order_or_404(session, order_id)
    if order.state != OrderState.CREATED.value:
        raise BusinessError(ErrorCode.ESCROW_STATE, "Order is not awaiting payment")
    await order_service.mark_paid(session, order, payment_ref=f"escrow-{order_id}")
    await session.commit()
    await session.refresh(order)
    return _order_to_schema(order)


@router.post("/{order_id}/deliver", response_model=OrderSchema)
async def mark_delivered(order_id: int, session: AsyncSession = Depends(get_db_session)) -> OrderSchema:
    order = await _get_order_or_404(session, order_id)
    await order_service.start_transfer(order)
    await order_service.mark_delivered(order)
    await session.commit()
    await session.refresh(order)
    return _order_to_schema(order)


@router.post("/{order_id}/confirm", response_model=OrderSchema)
async def confirm_order(order_id: int, session: AsyncSession = Depends(get_db_session)) -> OrderSchema:
    order = await _get_order_or_404(session, order_id)
    await order_service.complete(session, order)
    await session.commit()
    await session.refresh(order)
    return _order_to_schema(order)


@router.post("/{order_id}/dispute", response_model=OrderSchema)
async def dispute_order(
    order_id: int,
    payload: dict[str, Any],
    session: AsyncSession = Depends(get_db_session),
) -> OrderSchema:
    order = await _get_order_or_404(session, order_id)
    await order_service.dispute(order, {"evidence": payload.get("evidence", "")})
    await session.commit()
    await session.refresh(order)
    return _order_to_schema(order)
