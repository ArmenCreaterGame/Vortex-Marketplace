from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Dict, Protocol

from app.core.errors import BusinessError, ErrorCode
from app.domain.listings.models import Listing, GameStatus
from app.domain.orders.models import Order


class GameCapability(str, Enum):
    ESCROW = "escrow"
    DELIVERY_VERIFY = "delivery_verify"
    PRICE_SANITY = "price_sanity"


@dataclass
class AdapterPolicy:
    allowed: bool
    reason: str | None = None


class GameTradeAdapter(Protocol):
    code: str

    def capabilities(self) -> Dict[GameCapability, bool]:
        ...

    async def policy_check(self, listing: Listing) -> AdapterPolicy:
        ...

    async def price_sanity(self, order: Order) -> AdapterPolicy:
        ...

    async def initiate_transfer(self, order: Order, context: Dict[str, str]) -> AdapterPolicy:
        ...

    async def verify_transfer(self, order: Order) -> AdapterPolicy:
        ...

    async def confirm_transfer(self, order: Order) -> AdapterPolicy:
        ...

    async def cancel(self, order: Order) -> AdapterPolicy:
        ...


def enforce_policy(policy: AdapterPolicy) -> None:
    if not policy.allowed:
        raise BusinessError(ErrorCode.GAME_TOS_RESTRICTED, policy.reason or "Operation restricted")
