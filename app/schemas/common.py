from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ErrorSchema(BaseModel):
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None


class Pagination(BaseModel):
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)


class GameSchema(BaseModel):
    code: str
    title: str
    status: str
    capabilities: Dict[str, bool]
    restrictions: List[str]


class ListingSchema(BaseModel):
    id: int
    game_code: str
    seller_id: int
    category: str
    title: str
    description: str
    price_minor: int
    currency: str
    stock: int
    media: List[str]
    attributes: Dict[str, Any]
    status: str


class ListingCreateSchema(BaseModel):
    game_code: str
    category: str
    title: str
    description: str
    price_minor: int
    currency: str = "RUB"
    stock: int = 1
    media: List[str] = Field(default_factory=list)
    attributes: Dict[str, Any] = Field(default_factory=dict)


class OrderSchema(BaseModel):
    id: int
    listing_id: int
    buyer_id: int
    seller_id: int
    price_minor: int
    fee_minor: int
    state: str
    evidence_links: List[str]


class OrderCreateSchema(BaseModel):
    listing_id: int


class WalletSchema(BaseModel):
    balance_minor: int
    hold_minor: int


class WalletActionRequest(BaseModel):
    amount_minor: int
    provider: str = "cards_ru"


class LoyaltyResponse(BaseModel):
    level: int
    cashback_percent: float
    recent_events: List[Dict[str, Any]]


class VoteRequest(BaseModel):
    value: int
