from __future__ import annotations

import datetime as dt

import pytest

from app.core.errors import BusinessError, ErrorCode
from app.domain.orders.models import Order, OrderState
from app.domain.orders.state_machine import EscrowStateMachine, OrderEvent


@pytest.fixture
def order() -> Order:
    return Order(
        id=1,
        listing_id=1,
        buyer_id=1,
        seller_id=2,
        price_minor=1000,
        fee_minor=100,
        state=OrderState.CREATED.value,
        evidence_links=[],
    )


def test_happy_path(order: Order) -> None:
    machine = EscrowStateMachine()
    import asyncio
    asyncio.run(machine.transit(order, OrderEvent.PAID))
    assert order.state == OrderState.PAID.value
    assert order.paid_at is not None

    order.escrow_tx_id = "escrow-1"
    asyncio.run(machine.transit(order, OrderEvent.TRANSFER_STARTED))
    assert order.state == OrderState.IN_TRANSFER.value

    asyncio.run(machine.transit(order, OrderEvent.DELIVERED))
    assert order.state == OrderState.DELIVERED.value
    assert order.delivered_at is not None

    asyncio.run(machine.transit(order, OrderEvent.COMPLETED))
    assert order.state == OrderState.COMPLETED.value
    assert order.completed_at is not None


def test_dispute_requires_evidence(order: Order) -> None:
    machine = EscrowStateMachine()
    import asyncio
    asyncio.run(machine.transit(order, OrderEvent.PAID))
    order.escrow_tx_id = "escrow-1"
    asyncio.run(machine.transit(order, OrderEvent.TRANSFER_STARTED))
    asyncio.run(machine.transit(order, OrderEvent.DELIVERED))

    with pytest.raises(BusinessError) as exc:
        asyncio.run(machine.transit(order, OrderEvent.DISPUTED))
    assert exc.value.code == ErrorCode.ESCROW_STATE

    order.evidence_links = ["https://example.com/evidence"]
    asyncio.run(machine.transit(order, OrderEvent.DISPUTED))
    assert order.state == OrderState.DISPUTED.value


def test_invalid_transition(order: Order) -> None:
    machine = EscrowStateMachine()
    import asyncio
    with pytest.raises(BusinessError):
        asyncio.run(machine.transit(order, OrderEvent.COMPLETED))
