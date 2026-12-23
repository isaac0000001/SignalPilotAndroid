"""Pre-trade risk checks. These checks are conservative foundation controls, not a full margin model."""
from decimal import Decimal

from .domain import AccountSnapshot, OrderRequest, RiskLimits, Side


class RiskRejected(ValueError):
    pass


class RiskEngine:
    def __init__(self, limits: RiskLimits):
        self.limits = limits

    def check(self, order: OrderRequest, reference_price: Decimal, account: AccountSnapshot) -> None:
        if not reference_price.is_finite() or reference_price <= 0:
            raise RiskRejected("A valid positive reference price is required")
        if not order.quantity.is_finite() or order.quantity <= 0:
            raise RiskRejected("Order quantity must be positive and finite")

        notional = order.quantity * reference_price
        if notional > self.limits.max_order_notional:
            raise RiskRejected("Maximum order notional exceeded")
        if account.open_notional + notional > self.limits.max_open_notional:
            raise RiskRejected("Maximum open notional exceeded")
        if account.daily_realized_pnl <= -self.limits.max_daily_loss:
            raise RiskRejected("Daily loss limit reached")

        if order.stop_loss is not None:
            if order.side == Side.BUY and order.stop_loss >= reference_price:
                raise RiskRejected("Buy stop-loss must be below reference price")
            if order.side == Side.SELL and order.stop_loss <= reference_price:
                raise RiskRejected("Sell stop-loss must be above reference price")
        if order.take_profit is not None:
            if order.side == Side.BUY and order.take_profit <= reference_price:
                raise RiskRejected("Buy take-profit must be above reference price")
            if order.side == Side.SELL and order.take_profit >= reference_price:
                raise RiskRejected("Sell take-profit must be below reference price")
