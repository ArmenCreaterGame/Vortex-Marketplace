from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session
from app.repos.wallets import WalletRepository
from app.schemas.common import WalletActionRequest, WalletSchema
from app.services.payment_service import PaymentProviderCode, payment_service
from app.domain.wallet.models import WalletTransactionType

router = APIRouter(prefix="/wallet", tags=["wallet"])


USER_ID = 2


@router.get("", response_model=WalletSchema)
async def get_wallet(session: AsyncSession = Depends(get_db_session)) -> WalletSchema:
    wallet_repo = WalletRepository(session)
    wallet = await wallet_repo.get_or_create(USER_ID)
    await session.commit()
    return WalletSchema(balance_minor=wallet.balance_minor, hold_minor=wallet.hold_minor)


@router.post("/deposit", response_model=WalletSchema)
async def deposit(
    payload: WalletActionRequest,
    session: AsyncSession = Depends(get_db_session),
) -> WalletSchema:
    wallet_repo = WalletRepository(session)
    wallet = await wallet_repo.get_or_create(USER_ID)
    provider = PaymentProviderCode(payload.provider)
    result = await payment_service.deposit(provider, payload.amount_minor, {"user_id": str(USER_ID)})
    net_amount = payload.amount_minor - result.fee_minor
    await wallet_repo.add_transaction(
        user_id=USER_ID,
        tx_type=WalletTransactionType.DEPOSIT,
        amount_minor=payload.amount_minor,
        ref_type="payment",
        ref_id=None,
    )
    await wallet_repo.add_balance(wallet, net_amount)
    await session.commit()
    return WalletSchema(balance_minor=wallet.balance_minor, hold_minor=wallet.hold_minor)


@router.post("/withdraw", response_model=WalletSchema)
async def withdraw(
    payload: WalletActionRequest,
    session: AsyncSession = Depends(get_db_session),
) -> WalletSchema:
    wallet_repo = WalletRepository(session)
    wallet = await wallet_repo.get_or_create(USER_ID)
    provider = PaymentProviderCode(payload.provider)
    total = payload.amount_minor
    result = await payment_service.withdraw(provider, payload.amount_minor, {"user_id": str(USER_ID)})
    total += result.fee_minor
    if wallet.balance_minor < total:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient funds")
    await wallet_repo.subtract_balance(wallet, total)
    await wallet_repo.add_transaction(
        user_id=USER_ID,
        tx_type=WalletTransactionType.WITHDRAW,
        amount_minor=payload.amount_minor,
        ref_type="payment",
        ref_id=None,
    )
    await session.commit()
    return WalletSchema(balance_minor=wallet.balance_minor, hold_minor=wallet.hold_minor)
