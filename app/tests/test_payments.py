from __future__ import annotations

import pytest

from app.core.errors import BusinessError, ErrorCode
from app.services.payment_service import PaymentProviderCode, PaymentService


def test_cards_deposit_fee() -> None:
    service = PaymentService()
    import asyncio
    result = asyncio.run(service.deposit(PaymentProviderCode.CARDS_RU, 10000, {"user_id": "1"}))
    assert result.success
    assert result.fee_minor == 200


def test_disabled_crypto_provider() -> None:
    service = PaymentService()
    import asyncio
    with pytest.raises(BusinessError) as exc:
        asyncio.run(service.deposit(PaymentProviderCode.CRYPTO, 10000, {"user_id": "1"}))
    assert exc.value.code == ErrorCode.PAYMENT_FAILED
