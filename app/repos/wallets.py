from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.users.models import Wallet
from app.domain.wallet.models import WalletTransaction, WalletTransactionStatus, WalletTransactionType


class WalletRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_or_create(self, user_id: int) -> Wallet:
        wallet = await self._session.get(Wallet, user_id)
        if wallet is None:
            wallet = Wallet(user_id=user_id, balance_minor=0, hold_minor=0)
            self._session.add(wallet)
            await self._session.flush()
        return wallet

    async def add_balance(self, wallet: Wallet, amount_minor: int) -> Wallet:
        wallet.balance_minor += amount_minor
        self._session.add(wallet)
        await self._session.flush()
        return wallet

    async def subtract_balance(self, wallet: Wallet, amount_minor: int) -> Wallet:
        if wallet.balance_minor < amount_minor:
            raise ValueError("Insufficient funds")
        wallet.balance_minor -= amount_minor
        self._session.add(wallet)
        await self._session.flush()
        return wallet

    async def add_transaction(
        self,
        *,
        user_id: int,
        tx_type: WalletTransactionType,
        amount_minor: int,
        ref_type: str | None = None,
        ref_id: int | None = None,
        status: WalletTransactionStatus = WalletTransactionStatus.COMPLETED,
    ) -> WalletTransaction:
        tx = WalletTransaction(
            user_id=user_id,
            type=tx_type.value,
            amount_minor=amount_minor,
            ref_type=ref_type,
            ref_id=ref_id,
            status=status.value,
        )
        self._session.add(tx)
        await self._session.flush()
        return tx
