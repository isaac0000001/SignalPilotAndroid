from decimal import Decimal

import pytest

from apextrade_api.domain import AccountSnapshot, OrderRequest, RiskLimits, Side
from apextrade_api.execution import PaperExecutionGateway
from apextrade_api.risk import RiskEngine, RiskRejected


def request(client_id="test-order-0001", **kwargs):
    values = {
        "client_order_id": client_id,
        "symbol": "EURUSD",
        "side": Side.BUY,
        "quantity": Decimal("1000"),
    }
    values.update(kwargs)
    return OrderRequest(**values)


def gateway():
    return PaperExecutionGateway(RiskEngine(RiskLimits()))


def test_paper_order_fills_at_reference_price():
    result = gateway().submit(request(), Decimal("1.08000"))
    assert result.status == "FILLED"
    assert result.fill_price == Decimal("1.08000")


def test_duplicate_client_order_id_returns_same_order():
    engine = gateway()
    first = engine.submit(request(), Decimal("1.08"))
    second = engine.submit(request(), Decimal("1.08"))
    assert first.order_id == second.order_id
    assert len(engine.list_orders()) == 1


def test_duplicate_id_with_different_payload_is_rejected():
    engine = gateway()
    engine.submit(request(), Decimal("1.08"))
    with pytest.raises(ValueError):
        engine.submit(request(quantity=Decimal("2000")), Decimal("1.08"))


def test_notional_limit_rejects_order():
    engine = PaperExecutionGateway(
        RiskEngine(RiskLimits(max_order_notional=Decimal("100")))
    )
    with pytest.raises(RiskRejected):
        engine.submit(request(), Decimal("1.08"))


def test_buy_stop_loss_must_be_below_reference():
    engine = gateway()
    with pytest.raises(RiskRejected):
        engine.submit(
            request(client_order_id="test-order-0002", stop_loss=Decimal("1.09")),
            Decimal("1.08"),
        )


def test_daily_loss_limit_blocks_new_orders():
    risk = RiskEngine(RiskLimits(max_daily_loss=Decimal("100")))
    with pytest.raises(RiskRejected):
        risk.check(
            request(),
            Decimal("1.08"),
            AccountSnapshot(equity=Decimal("10000"), daily_realized_pnl=Decimal("-100")),
        )
