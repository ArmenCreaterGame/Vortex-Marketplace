from __future__ import annotations

import asyncio

from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message
from sqlalchemy import select

from app.core.config import settings
from app.core.db import session_scope
from app.domain.listings.models import Listing

bot = Bot(token=settings.telegram_bot_token)
dp = Dispatcher()


@dp.message(Command("start"))
async def cmd_start(message: Message) -> None:
    await message.answer("Добро пожаловать в VORTEX Marketplace! Используйте /list для просмотра предложений.")


@dp.message(Command("list"))
async def cmd_list(message: Message) -> None:
    async with session_scope() as session:
        result = await session.execute(select(Listing).order_by(Listing.created_at.desc()).limit(5))
        listings = list(result.scalars())
    if not listings:
        await message.answer("Пока нет активных лотов. Создайте свой с /sell")
        return
    text = "\n".join(
        f"#{listing.id}: {listing.title} — {listing.price_minor / 100:.2f} {listing.currency}" for listing in listings
    )
    await message.answer(text)


async def run_webhook() -> None:
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(run_webhook())
