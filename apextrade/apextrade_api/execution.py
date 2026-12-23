"""Paper-only execution gateway backed by transactional persistent storage."""
from decimal import Decimal

from .domain import AccountSnapshot, OrderRequest, OrderResult
from .persistence import PaperOrderRepository
from .risk import RiskEngine


class PaperExecutionGateway:
    def __init__(self, risk: RiskEngine, repository: PaperOrderRepository | None = None):
        self._risk = risk
        self._repository = repository or PaperOrderRepository()

    def submit(self, request: OrderRequest, reference_price: Decimal) -> OrderResult:
        return self._repository.submit(request, reference_price, self._risk)

    def list_orders(self) -> list[OrderResult]:
        return self._repository.list_orders()

    def account_snapshot(self) -> AccountSnapshot:
        return self._repository.account_snapshot()

    def audit_events(self, limit: int = 100) -> list[dict]:
        return self._repository.list_audit_events(limit)
