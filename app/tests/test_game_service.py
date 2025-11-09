from __future__ import annotations

import asyncio

import pytest

from app.core.errors import BusinessError, ErrorCode
from app.domain.listings.models import Game, GameStatus, Listing, ListingCategory
from app.services.game_service import game_service


def test_riot_restricted_listing() -> None:
    game = Game(id=4, code="RIOT", title="Riot Games", status=GameStatus.RESTRICTED.value)
    listing = Listing(
        game_id=game.id or 4,
        seller_id=1,
        category=ListingCategory.SKIN.value,
        title="Test",
        description="Restricted",
        price_minor=1000,
        currency="RUB",
        stock=1,
        media=[],
        attributes={},
    )
    listing.game = game
    with pytest.raises(BusinessError) as exc:
        asyncio.run(game_service.ensure_listing_allowed(listing))
    assert exc.value.code == ErrorCode.GAME_TOS_RESTRICTED
