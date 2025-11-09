from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List

from app.core.config import settings
from app.core.errors import BusinessError, ErrorCode
from app.domain.integrations.base import AdapterPolicy, GameCapability, GameTradeAdapter, enforce_policy
from app.domain.integrations.battle_net.adapter import BattleNetAdapter
from app.domain.integrations.epic.adapter import EpicAdapter
from app.domain.integrations.riot.adapter import RiotAdapter
from app.domain.integrations.steam.adapter import SteamAdapter
from app.domain.integrations.stub.adapter import StubAdapter
from app.domain.listings.models import Game, GameStatus, Listing
from app.domain.orders.models import Order


@dataclass
class GameAvailability:
    code: str
    title: str
    status: str
    capabilities: Dict[str, bool]
    restrictions: List[str]


class GameService:
    def __init__(self) -> None:
        self._adapters: Dict[str, GameTradeAdapter] = {}
        self._register_adapters()

    def _register_adapters(self) -> None:
        flags = settings.feature_flags
        if flags.steam_enabled:
            self._adapters[SteamAdapter.code] = SteamAdapter()
        if flags.epic_enabled:
            self._adapters[EpicAdapter.code] = EpicAdapter()
        if flags.battle_net_enabled:
            self._adapters[BattleNetAdapter.code] = BattleNetAdapter()
        if flags.riot_enabled:
            self._adapters[RiotAdapter.code] = RiotAdapter()
        self._adapters[StubAdapter.code] = StubAdapter()

    def availability(self, games: Iterable[Game]) -> List[GameAvailability]:
        response: List[GameAvailability] = []
        for game in games:
            adapter = self._adapters.get(game.code)
            restrictions: List[str] = []
            capabilities: Dict[str, bool] = {}
            if adapter:
                capabilities = {capability.value: allowed for capability, allowed in adapter.capabilities().items()}
                policy = AdapterPolicy(allowed=True)
                if isinstance(adapter, RiotAdapter):
                    policy = AdapterPolicy(allowed=False, reason="Trading restricted by publisher")
                if not policy.allowed:
                    restrictions.append(policy.reason or "Restricted")
            else:
                restrictions.append("Adapter disabled")
            response.append(
                GameAvailability(
                    code=game.code,
                    title=game.title,
                    status=game.status,
                    capabilities=capabilities,
                    restrictions=restrictions,
                )
            )
        return response

    async def ensure_listing_allowed(self, listing: Listing) -> None:
        adapter = self._require_adapter(listing.game.code)
        policy = await adapter.policy_check(listing)
        enforce_policy(policy)

    async def ensure_order_allowed(self, order: Order) -> None:
        adapter = self._require_adapter(order.listing.game.code)
        enforce_policy(await adapter.price_sanity(order))

    def _require_adapter(self, code: str) -> GameTradeAdapter:
        adapter = self._adapters.get(code)
        if not adapter:
            raise BusinessError(ErrorCode.GAME_TOS_RESTRICTED, f"Game {code} is not enabled")
        return adapter


game_service = GameService()
