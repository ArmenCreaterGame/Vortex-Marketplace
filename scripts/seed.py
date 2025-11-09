from __future__ import annotations

import asyncio

from sqlalchemy import func, select

from app.core.db import session_scope
from app.domain.listings.models import Game, GameStatus, Listing, ListingCategory, ListingStatus
from app.domain.users.models import Profile, User, UserStatus, Wallet


async def seed() -> None:
    async with session_scope() as session:
        for code, title, status in [
            ("CS2", "Counter-Strike 2", GameStatus.ACTIVE.value),
            ("RUST", "Rust", GameStatus.ACTIVE.value),
            ("DOTA2", "Dota 2", GameStatus.ACTIVE.value),
            ("RIOT", "Riot Games", GameStatus.RESTRICTED.value),
        ]:
            exists = await session.scalar(select(Game.id).where(Game.code == code))
            if not exists:
                session.add(Game(code=code, title=title, status=status))

        for tg_user_id, username, roles in [
            (1001, "seller_one", "user"),
            (2002, "buyer_two", "user"),
        ]:
            user = await session.scalar(select(User).where(User.tg_user_id == tg_user_id))
            if not user:
                user = User(tg_user_id=tg_user_id, roles=roles, status=UserStatus.ACTIVE.value)
                session.add(user)
                await session.flush()
                session.add(Profile(user_id=user.id, username=username))
                session.add(Wallet(user_id=user.id, balance_minor=50000 if tg_user_id == 1001 else 30000, hold_minor=0))

        await session.commit()

    async with session_scope() as session:
        listing_exists = await session.scalar(select(func.count(Listing.id)))
        if listing_exists:
            return
        cs2 = await session.scalar(select(Game).where(Game.code == "CS2"))
        seller = await session.scalar(select(User).where(User.tg_user_id == 1001))
        if cs2 and seller:
            listing = Listing(
                game_id=cs2.id,
                seller_id=seller.id,
                category=ListingCategory.SKIN.value,
                title="AK-47 | Redline",
                description="Minimal Wear",
                price_minor=150_000,
                currency="RUB",
                stock=1,
                media=[],
                attributes={"wear": "MW"},
                status=ListingStatus.PUBLISHED.value,
            )
            listing.game = cs2
            session.add(listing)
            await session.commit()


def main() -> None:
    asyncio.run(seed())


if __name__ == "__main__":
    main()
