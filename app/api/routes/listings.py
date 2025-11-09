from __future__ import annotations

import datetime as dt

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session
from app.domain.listings.models import Listing
from app.repos.games import GameRepository
from app.repos.listings import ListingRepository
from app.schemas.common import ListingCreateSchema, ListingSchema
from app.services.game_service import game_service

router = APIRouter(prefix="/listings", tags=["listings"])


def _listing_to_schema(listing: Listing) -> ListingSchema:
    game_code = listing.game.code if listing.game else "UNKNOWN"
    return ListingSchema(
        id=listing.id,
        game_code=game_code,
        seller_id=listing.seller_id,
        category=listing.category,
        title=listing.title,
        description=listing.description,
        price_minor=listing.price_minor,
        currency=listing.currency,
        stock=listing.stock,
        media=listing.media,
        attributes=listing.attributes,
        status=listing.status,
    )


@router.get("", response_model=list[ListingSchema])
async def list_listings(
    session: AsyncSession = Depends(get_db_session),
    game: list[str] | None = Query(default=None),
    category: list[str] | None = Query(default=None),
    price_from: int | None = Query(default=None, ge=0),
    price_to: int | None = Query(default=None, ge=0),
) -> list[ListingSchema]:
    listings = await ListingRepository(session).list(
        game_codes=game,
        categories=category,
        price_from=price_from,
        price_to=price_to,
    )
    return [_listing_to_schema(listing) for listing in listings]


@router.post("", response_model=ListingSchema, status_code=status.HTTP_201_CREATED)
async def create_listing(
    payload: ListingCreateSchema,
    session: AsyncSession = Depends(get_db_session),
) -> ListingSchema:
    games_repo = GameRepository(session)
    game = await games_repo.get_by_code(payload.game_code)
    if not game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")

    listing = Listing(
        game_id=game.id,
        seller_id=1,
        category=payload.category,
        title=payload.title,
        description=payload.description,
        price_minor=payload.price_minor,
        currency=payload.currency,
        stock=payload.stock,
        media=payload.media,
        attributes=payload.attributes,
        status="PUBLISHED",
        created_at=dt.datetime.utcnow(),
    )
    listing.game = game
    await game_service.ensure_listing_allowed(listing)
    listing = await ListingRepository(session).create(listing)
    await session.commit()
    return _listing_to_schema(listing)
