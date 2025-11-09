from __future__ import annotations

from typing import Dict

from app.domain.integrations.base import AdapterPolicy, GameCapability, GameTradeAdapter
from app.domain.listings.models import Listing
from app.domain.orders.models import Order


class RiotAdapter(GameTradeAdapter):
    code = "RIOT"

    def capabilities(self) -> Dict[GameCapability, bool]:
        return {
            GameCapability.ESCROW: False,
            GameCapability.DELIVERY_VERIFY: False,
            GameCapability.PRICE_SANITY: False,
        }

    async def policy_check(self, listing: Listing) -> AdapterPolicy:
        return AdapterPolicy(allowed=False, reason="Trading not permitted per Riot ToS")

    async def price_sanity(self, order: Order) -> AdapterPolicy:
        return AdapterPolicy(allowed=False, reason="Trading restricted")

    async def initiate_transfer(self, order: Order, context: Dict[str, str]) -> AdapterPolicy:
        return AdapterPolicy(allowed=False, reason="Trading restricted")

    async def verify_transfer(self, order: Order) -> AdapterPolicy:
        return AdapterPolicy(allowed=False, reason="Trading restricted")

    async def confirm_transfer(self, order: Order) -> AdapterPolicy:
        return AdapterPolicy(allowed=False, reason="Trading restricted")

    async def cancel(self, order: Order) -> AdapterPolicy:
        return AdapterPolicy(allowed=True)
