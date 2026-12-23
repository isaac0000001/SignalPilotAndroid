"""Transactional persistence for ApexTrade's paper-trading ledger.

PostgreSQL is required in production. SQLite is supported for local development
and isolated tests only. This repository deliberately stores paper fills only.
"""
from __future__ import annotations

import json
import os
from decimal import Decimal
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import Column, DateTime, Integer, MetaData, Numeric, String, Table, create_engine, select, update
from sqlalchemy.engine import Engine
from sqlalchemy.exc import IntegrityError

from .domain import AccountSnapshot, OrderRequest, OrderResult
from .risk import RiskEngine

metadata = MetaData()
orders = Table(
    "apextrade_paper_orders", metadata,
    Column("client_order_id", String(80), primary_key=True),
    Column("order_id", String(36), nullable=False, unique=True),
    Column("request_json", String, nullable=False),
    Column("result_json", String, nullable=False),
)
audit_events = Table(
    "apextrade_audit_events", metadata,
    Column("event_id", Integer, primary_key=True, autoincrement=True),
    Column("event_type", String(40), nullable=False),
    Column("client_order_id", String(80), nullable=False, index=True),
    Column("order_id", String(36), nullable=False),
    Column("symbol", String(30), nullable=False),
    Column("side", String(8), nullable=False),
    Column("quantity", Numeric(24, 8), nullable=False),
    Column("price", Numeric(24, 8), nullable=False),
    Column("occurred_at", DateTime(timezone=True), nullable=False),
)
accounts = Table(
    "apextrade_paper_account", metadata,
    Column("account_id", String(32), primary_key=True),
    Column("equity", Numeric(24, 8), nullable=False),
    Column("open_notional", Numeric(24, 8), nullable=False),
    Column("daily_realized_pnl", Numeric(24, 8), nullable=False),
)


def build_engine(database_url: str | None = None) -> Engine:
    url = database_url or os.getenv("APEXTRADE_DATABASE_URL")
    if not url:
        if os.getenv("APEXTRADE_ENV", "development").lower() == "production":
            raise RuntimeError("APEXTRADE_DATABASE_URL must be configured in production")
        path = Path(os.getenv("APEXTRADE_SQLITE_PATH", ".apextrade-dev.db"))
        path.parent.mkdir(parents=True, exist_ok=True)
        url = f"sqlite:///{path.as_posix()}"
    if url.startswith("postgres://"):
        url = "postgresql+psycopg://" + url[len("postgres://"):]
    elif url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    if url.startswith("sqlite"):
        return create_engine(url, connect_args={"check_same_thread": False}, future=True)
    return create_engine(url, pool_pre_ping=True, pool_recycle=300, future=True)


class PaperOrderRepository:
    def __init__(self, engine: Engine | None = None):
        # Isolated in-memory storage is the safe default for unit tests.
        self.engine = engine or create_engine(
            "sqlite://", connect_args={"check_same_thread": False}, future=True
        )
        metadata.create_all(self.engine)
        with self.engine.begin() as connection:
            row = connection.execute(
                select(accounts.c.account_id).where(accounts.c.account_id == "paper")
            ).first()
            if row is None:
                connection.execute(accounts.insert().values(
                    account_id="paper", equity=Decimal("10000"),
                    open_notional=Decimal("0"), daily_realized_pnl=Decimal("0"),
                ))

    @staticmethod
    def _request_json(request: OrderRequest) -> str:
        return json.dumps(request.model_dump(mode="json"), sort_keys=True, separators=(",", ":"))

    @staticmethod
    def _result(row) -> OrderResult:
        return OrderResult.model_validate_json(row["result_json"])

    def submit(self, request: OrderRequest, price: Decimal, risk: RiskEngine) -> OrderResult:
        request_json = self._request_json(request)
        try:
            with self.engine.begin() as connection:
                existing = connection.execute(
                    select(orders).where(orders.c.client_order_id == request.client_order_id)
                ).mappings().first()
                if existing:
                    if existing["request_json"] != request_json:
                        raise ValueError("client_order_id already used for a different order")
                    return self._result(existing)

                account_query = select(accounts).where(accounts.c.account_id == "paper")
                if self.engine.dialect.name == "postgresql":
                    account_query = account_query.with_for_update()
                account_row = connection.execute(account_query).mappings().one()
                snapshot = AccountSnapshot(
                    equity=Decimal(account_row["equity"]),
                    open_notional=Decimal(account_row["open_notional"]),
                    daily_realized_pnl=Decimal(account_row["daily_realized_pnl"]),
                )
                risk.check(request, price, snapshot)
                result = OrderResult(
                    client_order_id=request.client_order_id, symbol=request.symbol,
                    side=request.side, quantity=request.quantity,
                    status="FILLED", fill_price=price,
                )
                connection.execute(orders.insert().values(
                    client_order_id=request.client_order_id,
                    order_id=result.order_id,
                    request_json=request_json,
                    result_json=result.model_dump_json(),
                ))
                connection.execute(
                    update(accounts)
                    .where(accounts.c.account_id == "paper")
                    .values(open_notional=snapshot.open_notional + request.quantity * price)
                )
                connection.execute(audit_events.insert().values(
                    event_type="PAPER_ORDER_FILLED",
                    client_order_id=request.client_order_id,
                    order_id=result.order_id,
                    symbol=request.symbol,
                    side=request.side.value,
                    quantity=request.quantity,
                    price=price,
                    occurred_at=datetime.now(timezone.utc),
                ))
                return result
        except IntegrityError:
            # A concurrent retry may win the unique client-order-ID constraint.
            with self.engine.connect() as connection:
                existing = connection.execute(
                    select(orders).where(orders.c.client_order_id == request.client_order_id)
                ).mappings().first()
            if existing and existing["request_json"] == request_json:
                return self._result(existing)
            if existing:
                raise ValueError("client_order_id already used for a different order")
            raise

    def list_orders(self) -> list[OrderResult]:
        with self.engine.connect() as connection:
            rows = connection.execute(select(orders).order_by(orders.c.client_order_id)).mappings().all()
        return [self._result(row) for row in rows]

    def list_audit_events(self, limit: int = 100) -> list[dict]:
        bounded_limit = max(1, min(limit, 500))
        with self.engine.connect() as connection:
            rows = connection.execute(
                select(audit_events).order_by(audit_events.c.event_id.desc()).limit(bounded_limit)
            ).mappings().all()
        return [
            {
                "event_id": row["event_id"],
                "event_type": row["event_type"],
                "client_order_id": row["client_order_id"],
                "order_id": row["order_id"],
                "symbol": row["symbol"],
                "side": row["side"],
                "quantity": str(row["quantity"]),
                "price": str(row["price"]),
                "occurred_at": row["occurred_at"].isoformat(),
            }
            for row in rows
        ]

    def account_snapshot(self) -> AccountSnapshot:
        with self.engine.connect() as connection:
            row = connection.execute(
                select(accounts).where(accounts.c.account_id == "paper")
            ).mappings().one()
        return AccountSnapshot(
            equity=Decimal(row["equity"]),
            open_notional=Decimal(row["open_notional"]),
            daily_realized_pnl=Decimal(row["daily_realized_pnl"]),
        )
