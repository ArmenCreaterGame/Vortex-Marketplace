from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from enum import Enum
from typing import Callable, Dict, Protocol

from app.core.errors import BusinessError, ErrorCode
from app.domain.orders.models import Order, OrderState


class OrderEvent(str, Enum):
    PAID = "paid"
    TRANSFER_STARTED = "transfer_started"
    DELIVERED = "delivered"
    COMPLETED = "completed"
    DISPUTED = "disputed"
    REFUNDED = "refunded"


class EventSink(Protocol):
    async def emit(self, order: Order, event: OrderEvent) -> None:
        ...


@dataclass
class Transition:
    source: OrderState
    target: OrderState
    validator: Callable[[Order], None]
    on_transition: Callable[[Order], None]


class EscrowStateMachine:
    def __init__(self, event_sink: EventSink | None = None) -> None:
        self._event_sink = event_sink
        self._transitions: Dict[OrderEvent, Transition] = {
            OrderEvent.PAID: Transition(
                source=OrderState.CREATED,
                target=OrderState.PAID,
                validator=self._validate_payment,
                on_transition=self._mark_paid,
            ),
            OrderEvent.TRANSFER_STARTED: Transition(
                source=OrderState.PAID,
                target=OrderState.IN_TRANSFER,
                validator=self._validate_transfer_start,
                on_transition=self._mark_transfer,
            ),
            OrderEvent.DELIVERED: Transition(
                source=OrderState.IN_TRANSFER,
                target=OrderState.DELIVERED,
                validator=self._validate_delivery,
                on_transition=self._mark_delivered,
            ),
            OrderEvent.COMPLETED: Transition(
                source=OrderState.DELIVERED,
                target=OrderState.COMPLETED,
                validator=self._validate_completion,
                on_transition=self._mark_completed,
            ),
            OrderEvent.DISPUTED: Transition(
                source=OrderState.DELIVERED,
                target=OrderState.DISPUTED,
                validator=self._validate_dispute,
                on_transition=self._mark_disputed,
            ),
            OrderEvent.REFUNDED: Transition(
                source=OrderState.DISPUTED,
                target=OrderState.REFUNDED,
                validator=self._validate_refund,
                on_transition=self._mark_refunded,
            ),
        }

    async def transit(self, order: Order, event: OrderEvent) -> Order:
        transition = self._transitions.get(event)
        if transition is None:
            raise BusinessError(ErrorCode.ESCROW_STATE, f"Unsupported event {event}")

        if OrderState(order.state) != transition.source:
            raise BusinessError(
                ErrorCode.ESCROW_STATE,
                f"Invalid transition {order.state} -> {transition.target.value}",
            )

        transition.validator(order)
        transition.on_transition(order)
        if self._event_sink:
            await self._event_sink.emit(order, event)
        return order

    def _validate_payment(self, order: Order) -> None:
        if order.price_minor <= 0:
            raise BusinessError(ErrorCode.ESCROW_STATE, "Order price must be positive")

    def _validate_transfer_start(self, order: Order) -> None:
        if order.fee_minor < 0:
            raise BusinessError(ErrorCode.ESCROW_STATE, "Fee must be non-negative")

    def _validate_delivery(self, order: Order) -> None:
        if order.escrow_tx_id is None:
            raise BusinessError(ErrorCode.ESCROW_STATE, "Escrow transaction missing")

    def _validate_completion(self, order: Order) -> None:
        if order.delivered_at is None:
            raise BusinessError(ErrorCode.ESCROW_STATE, "Order not delivered")

    def _validate_dispute(self, order: Order) -> None:
        if not order.evidence_links:
            raise BusinessError(ErrorCode.ESCROW_STATE, "Evidence required")

    def _validate_refund(self, order: Order) -> None:
        if order.disputed_at is None:
            raise BusinessError(ErrorCode.ESCROW_STATE, "Dispute required before refund")

    def _mark_paid(self, order: Order) -> None:
        order.state = OrderState.PAID.value
        order.paid_at = dt.datetime.utcnow()

    def _mark_transfer(self, order: Order) -> None:
        order.state = OrderState.IN_TRANSFER.value

    def _mark_delivered(self, order: Order) -> None:
        order.state = OrderState.DELIVERED.value
        order.delivered_at = dt.datetime.utcnow()

    def _mark_completed(self, order: Order) -> None:
        order.state = OrderState.COMPLETED.value
        order.completed_at = dt.datetime.utcnow()

    def _mark_disputed(self, order: Order) -> None:
        order.state = OrderState.DISPUTED.value
        order.disputed_at = dt.datetime.utcnow()

    def _mark_refunded(self, order: Order) -> None:
        order.state = OrderState.REFUNDED.value
        order.refunded_at = dt.datetime.utcnow()
