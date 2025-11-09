from __future__ import annotations

from typing import Dict

from app.domain.integrations.base import AdapterPolicy, GameCapability, GameTradeAdapter
from app.domain.listings.models import Listing
from app.domain.orders.models import Order


class EpicAdapter(GameTradeAdapter):
    code = "RUST"

    def capabilities(self) -> Dict[GameCapability, bool]:
        return {
            GameCapability.ESCROW: True,
            GameCapability.DELIVERY_VERIFY: False,
            GameCapability.PRICE_SANITY: True,
        }

    async def policy_check(self, listing: Listing) -> AdapterPolicy:
        return AdapterPolicy(allowed=True)

    async def price_sanity(self, order: Order) -> AdapterPolicy:
        return AdapterPolicy(allowed=True)

    async def initiate_transfer(self, order: Order, context: Dict[str, str]) -> AdapterPolicy:
        return AdapterPolicy(allowed=True)

    async def verify_transfer(self, order: Order) -> AdapterPolicy:
        return AdapterPolicy(allowed=False, reason="Manual verification required")

    async def confirm_transfer(self, order: Order) -> AdapterPolicy:
        return AdapterPolicy(allowed=True)

    async def cancel(self, order: Order) -> AdapterPolicy:
        return AdapterPolicy(allowed=True)
