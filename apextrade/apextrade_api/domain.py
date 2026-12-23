"""Core domain types. Monetary and price values use Decimal to avoid float drift."""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from enum import StrEnum
from uuid import uuid4

from pydantic import BaseModel, Field, model_validator


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Side(StrEnum):
    BUY = "BUY"
    SELL = "SELL"


class OrderStatus(StrEnum):
    ACCEPTED = "ACCEPTED"
    FILLED = "FILLED"
    REJECTED = "REJECTED"


class OrderRequest(BaseModel):
    client_order_id: str = Field(min_length=8, max_length=80)
    symbol: str = Field(min_length=3, max_length=30, pattern=r"^[A-Z0-9._/-]+$")
    side: Side
    quantity: Decimal = Field(gt=0, max_digits=18, decimal_places=8)
    stop_loss: Decimal | None = Field(default=None, gt=0)
    take_profit: Decimal | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def validate_protection(self):
        if self.stop_loss is not None and self.take_profit is not None:
            if self.stop_loss == self.take_profit:
                raise ValueError("Stop-loss and take-profit must differ")
        return self


class OrderResult(BaseModel):
    order_id: str = Field(default_factory=lambda: str(uuid4()))
    client_order_id: str
    symbol: str
    side: Side
    quantity: Decimal
    status: OrderStatus
    fill_price: Decimal | None = None
    reason: str | None = None
    created_at: datetime = Field(default_factory=utc_now)


class RiskLimits(BaseModel):
    max_order_notional: Decimal = Field(default=Decimal("10000"), gt=0)
    max_open_notional: Decimal = Field(default=Decimal("25000"), gt=0)
    max_daily_loss: Decimal = Field(default=Decimal("500"), gt=0)


class AccountSnapshot(BaseModel):
    equity: Decimal = Field(gt=0)
    open_notional: Decimal = Field(default=Decimal("0"), ge=0)
    daily_realized_pnl: Decimal = Decimal("0")
