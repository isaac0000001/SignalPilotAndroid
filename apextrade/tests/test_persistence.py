from decimal import Decimal

from sqlalchemy import create_engine

from apextrade_api.domain import OrderRequest, RiskLimits, Side
from apextrade_api.persistence import PaperOrderRepository
from apextrade_api.risk import RiskEngine


def make_request(client_id="persist-order-0001"):
    return OrderRequest(
        client_order_id=client_id,
        symbol="EURUSD",
        side=Side.BUY,
        quantity=Decimal("1000"),
    )


def test_order_and_exposure_survive_repository_restart(tmp_path):
    db_path = tmp_path / "apextrade-test.db"
    url = f"sqlite:///{db_path}"
    first = PaperOrderRepository(create_engine(url, future=True))
    original = first.submit(make_request(), Decimal("1.08"), RiskEngine(RiskLimits()))
    assert first.account_snapshot().open_notional == Decimal("1080.00000000")

    second = PaperOrderRepository(create_engine(url, future=True))
    restored = second.list_orders()
    assert len(restored) == 1
    assert restored[0].order_id == original.order_id
    assert second.account_snapshot().open_notional == Decimal("1080.00000000")


def test_persistent_idempotency_rejects_changed_payload(tmp_path):
    db_path = tmp_path / "apextrade-idempotency.db"
    repository = PaperOrderRepository(create_engine(f"sqlite:///{db_path}", future=True))
    repository.submit(make_request(), Decimal("1.08"), RiskEngine(RiskLimits()))
    changed = make_request()
    changed.quantity = Decimal("2000")

    import pytest
    with pytest.raises(ValueError, match="different order"):
        repository.submit(changed, Decimal("1.08"), RiskEngine(RiskLimits()))


def test_order_submission_writes_audit_event_in_same_store(tmp_path):
    db_path = tmp_path / "apextrade-audit.db"
    repository = PaperOrderRepository(create_engine(f"sqlite:///{db_path}", future=True))
    repository.submit(make_request("audit-order-0001"), Decimal("1.08"), RiskEngine(RiskLimits()))

    events = repository.list_audit_events()
    assert len(events) == 1
    assert events[0]["event_type"] == "PAPER_ORDER_FILLED"
    assert events[0]["client_order_id"] == "audit-order-0001"
