"""Paper-only execution gateway with strict idempotency protection."""
from decimal import Decimal
from threading import RLock

from .domain import AccountSnapshot, OrderRequest, OrderResult, OrderStatus
from .risk import RiskEngine


class PaperExecutionGateway:
    def __init__(self, risk: RiskEngine):
        self._risk = risk
        self._orders: dict[str, OrderResult] = {}
        self._requests: dict[str, OrderRequest] = {}
        self._lock = RLock()
        self._account = AccountSnapshot(equity=Decimal("10000"))

    def submit(self, request: OrderRequest, reference_price: Decimal) -> OrderResult:
        with self._lock:
            existing = self._orders.get(request.client_order_id)
            if existing:
                if self._requests[request.client_order_id] != request:
                    raise ValueError("client_order_id already used for a different order")
                return existing
            self._risk.check(request, reference_price, self._account)
            result = OrderResult(
                client_order_id=request.client_order_id, symbol=request.symbol,
                side=request.side, quantity=request.quantity,
                status=OrderStatus.FILLED, fill_price=reference_price,
            )
            self._orders[request.client_order_id] = result
            self._requests[request.client_order_id] = request.model_copy(deep=True)
            self._account.open_notional += request.quantity * reference_price
            return result

    def list_orders(self) -> list[OrderResult]:
        with self._lock:
            return list(self._orders.values())

    def account_snapshot(self) -> AccountSnapshot:
        with self._lock:
            return self._account.model_copy(deep=True)
