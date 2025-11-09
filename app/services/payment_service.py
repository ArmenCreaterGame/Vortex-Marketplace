from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Dict

from dataclasses import dataclass
from enum import Enum
from typing import Dict

from app.core.config import settings
from app.core.errors import BusinessError, ErrorCode


class PaymentProviderCode(str, Enum):
    CARDS_RU = "cards_ru"
    CRYPTO = "crypto"


@dataclass
class PaymentResult:
    success: bool
    external_id: str | None = None
    fee_minor: int = 0
    message: str | None = None


class PaymentProvider:
    code: PaymentProviderCode

    async def deposit(self, amount_minor: int, payload: Dict[str, str]) -> PaymentResult:
        raise NotImplementedError

    async def withdraw(self, amount_minor: int, payload: Dict[str, str]) -> PaymentResult:
        raise NotImplementedError


class CardsRUProvider(PaymentProvider):
    code = PaymentProviderCode.CARDS_RU

    async def deposit(self, amount_minor: int, payload: Dict[str, str]) -> PaymentResult:
        fee = int(amount_minor * 0.02)
        return PaymentResult(success=True, external_id="cards-" + payload.get("user_id", "0"), fee_minor=fee)

    async def withdraw(self, amount_minor: int, payload: Dict[str, str]) -> PaymentResult:
        fee = max(10, int(amount_minor * 0.01))
        return PaymentResult(success=True, external_id="withdraw-" + payload.get("user_id", "0"), fee_minor=fee)


class CryptoProvider(PaymentProvider):
    code = PaymentProviderCode.CRYPTO

    async def deposit(self, amount_minor: int, payload: Dict[str, str]) -> PaymentResult:
        return PaymentResult(success=True, external_id="crypto-dep", fee_minor=int(amount_minor * 0.005))

    async def withdraw(self, amount_minor: int, payload: Dict[str, str]) -> PaymentResult:
        return PaymentResult(success=True, external_id="crypto-wd", fee_minor=int(amount_minor * 0.01))


class PaymentService:
    def __init__(self) -> None:
        self.providers: Dict[PaymentProviderCode, PaymentProvider] = {PaymentProviderCode.CARDS_RU: CardsRUProvider()}
        if settings.feature_flags.crypto_payments_enabled:
            self.providers[PaymentProviderCode.CRYPTO] = CryptoProvider()

    def get_provider(self, code: PaymentProviderCode) -> PaymentProvider:
        provider = self.providers.get(code)
        if not provider:
            raise BusinessError(ErrorCode.PAYMENT_FAILED, "Payment provider disabled")
        return provider

    async def deposit(self, code: PaymentProviderCode, amount_minor: int, payload: Dict[str, str]) -> PaymentResult:
        provider = self.get_provider(code)
        result = await provider.deposit(amount_minor, payload)
        if not result.success:
            raise BusinessError(ErrorCode.PAYMENT_FAILED, result.message or "Deposit failed")
        return result

    async def withdraw(self, code: PaymentProviderCode, amount_minor: int, payload: Dict[str, str]) -> PaymentResult:
        provider = self.get_provider(code)
        result = await provider.withdraw(amount_minor, payload)
        if not result.success:
            raise BusinessError(ErrorCode.PAYMENT_FAILED, result.message or "Withdraw failed")
        return result


payment_service = PaymentService()
