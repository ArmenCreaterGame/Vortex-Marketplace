from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.orders.models import Order, OrderState
from app.domain.orders.state_machine import EscrowStateMachine, OrderEvent
from app.domain.wallet.models import WalletTransaction, WalletTransactionStatus, WalletTransactionType


@dataclass
class FeeBreakdown:
    platform_fee_minor: int
    escrow_hold_minor: int


class OrderService:
    def __init__(self, state_machine: EscrowStateMachine) -> None:
        self.state_machine = state_machine

    def calculate_fees(self, price_minor: int) -> FeeBreakdown:
        platform_fee = int(price_minor * 0.1)
        return FeeBreakdown(platform_fee_minor=platform_fee, escrow_hold_minor=price_minor)

    async def mark_paid(self, session: AsyncSession, order: Order, payment_ref: str) -> Order:
        order.escrow_tx_id = payment_ref
        await self.state_machine.transit(order, OrderEvent.PAID)
        await self._append_wallet_entry(session, order.buyer_id, WalletTransactionType.ESCROW_HOLD, order.price_minor, order.id)
        return order

    async def start_transfer(self, order: Order) -> Order:
        await self.state_machine.transit(order, OrderEvent.TRANSFER_STARTED)
        return order

    async def mark_delivered(self, order: Order) -> Order:
        await self.state_machine.transit(order, OrderEvent.DELIVERED)
        return order

    async def complete(self, session: AsyncSession, order: Order) -> Order:
        await self.state_machine.transit(order, OrderEvent.COMPLETED)
        await self._append_wallet_entry(
            session,
            order.seller_id,
            WalletTransactionType.ESCROW_RELEASE,
            order.price_minor - order.fee_minor,
            order.id,
            status=WalletTransactionStatus.COMPLETED,
        )
        return order

    async def dispute(self, order: Order, evidence: Dict[str, str]) -> Order:
        order.evidence_links = list(evidence.values())
        await self.state_machine.transit(order, OrderEvent.DISPUTED)
        return order

    async def refund(self, session: AsyncSession, order: Order) -> Order:
        await self.state_machine.transit(order, OrderEvent.REFUNDED)
        await self._append_wallet_entry(
            session,
            order.buyer_id,
            WalletTransactionType.REFUND,
            order.price_minor,
            order.id,
            status=WalletTransactionStatus.COMPLETED,
        )
        return order

    async def _append_wallet_entry(
        self,
        session: AsyncSession,
        user_id: int,
        tx_type: WalletTransactionType,
        amount_minor: int,
        order_id: int,
        status: WalletTransactionStatus = WalletTransactionStatus.PENDING,
    ) -> WalletTransaction:
        tx = WalletTransaction(
            user_id=user_id,
            type=tx_type.value,
            amount_minor=amount_minor,
            ref_type="order",
            ref_id=order_id,
            status=status.value,
        )
        session.add(tx)
        await session.flush()
        return tx


def build_order_service() -> OrderService:
    return OrderService(EscrowStateMachine())
