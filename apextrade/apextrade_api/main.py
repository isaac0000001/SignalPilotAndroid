"""ApexTrade API foundation. Paper mode only; no live broker connection exists."""
from decimal import Decimal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .domain import OrderRequest, OrderResult, RiskLimits
from .execution import PaperExecutionGateway
from .risk import RiskEngine, RiskRejected

app = FastAPI(
    title="ApexTrade API",
    version="0.1.0",
    description="Personal multi-asset trading platform foundation. Paper execution only.",
)

gateway = PaperExecutionGateway(RiskEngine(RiskLimits()))
REFERENCE_PRICES = {
    "EURUSD": Decimal("1.08000"),
    "GBPUSD": Decimal("1.27000"),
    "USDJPY": Decimal("150.000"),
    "XAUUSD": Decimal("2050.00"),
    "US30": Decimal("38000.00"),
    "NAS100": Decimal("17000.00"),
}


class SubmitOrder(BaseModel):
    order: OrderRequest
    acknowledged_paper_mode: bool = Field(
        description="Must be true to acknowledge that this endpoint only simulates execution."
    )


@app.get("/health")
def health():
    return {"service": "apextrade-api", "status": "ok", "execution_mode": "PAPER_ONLY"}


@app.get("/v1/markets")
def markets():
    return [
        {"symbol": symbol, "reference_price": str(price), "source": "STATIC_DEVELOPMENT_FIXTURE"}
        for symbol, price in REFERENCE_PRICES.items()
    ]


@app.get("/v1/orders", response_model=list[OrderResult])
def list_orders():
    return gateway.list_orders()


@app.post("/v1/orders", response_model=OrderResult)
def submit_order(payload: SubmitOrder):
    if not payload.acknowledged_paper_mode:
        raise HTTPException(status_code=400, detail="Paper-mode acknowledgement is required")
    request = payload.order
    price = REFERENCE_PRICES.get(request.symbol)
    if price is None:
        raise HTTPException(status_code=422, detail="Symbol is not in the development market fixture")
    try:
        return gateway.submit(request, price)
    except (RiskRejected, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/v1/account")
def account():
    snapshot = gateway.account_snapshot()
    return snapshot.model_dump(mode="json")
