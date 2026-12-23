"""ApexTrade API foundation. Paper mode only; no live broker connection exists."""
import os
import secrets
from decimal import Decimal
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .domain import OrderRequest, OrderResult, RiskLimits
from .execution import PaperExecutionGateway
from .persistence import PaperOrderRepository, build_engine
from .risk import RiskEngine, RiskRejected

API_KEY = os.getenv("APEXTRADE_API_KEY", "")
APP_ENV = os.getenv("APEXTRADE_ENV", "development").lower()
app = FastAPI(
    title="ApexTrade API", version="0.3.0",
    description="Personal multi-asset trading platform foundation. Paper execution only.",
    docs_url="/docs" if APP_ENV != "production" else None, redoc_url=None,
)
allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "APEXTRADE_CORS_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000",
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-API-Key"],
)
# A single persistent repository is shared by API requests. Production startup
# refuses to use SQLite or an implicit development database.
database_engine = build_engine()
if APP_ENV == "production" and database_engine.dialect.name != "postgresql":
    raise RuntimeError("A PostgreSQL database is required when APEXTRADE_ENV=production")
gateway = PaperExecutionGateway(
    RiskEngine(RiskLimits()),
    PaperOrderRepository(database_engine),
)
REFERENCE_PRICES = {
    "EURUSD": Decimal("1.08000"), "GBPUSD": Decimal("1.27000"),
    "USDJPY": Decimal("150.000"), "XAUUSD": Decimal("2050.00"),
    "US30": Decimal("38000.00"), "NAS100": Decimal("17000.00"),
}


def require_api_key(x_api_key: str | None = Header(default=None)) -> None:
    if not API_KEY:
        raise HTTPException(status_code=503, detail="API access is not configured")
    if not x_api_key or not secrets.compare_digest(x_api_key, API_KEY):
        raise HTTPException(status_code=401, detail="Invalid API key")


class SubmitOrder(BaseModel):
    order: OrderRequest
    acknowledged_paper_mode: bool = Field(
        description="Must be true to acknowledge that this endpoint only simulates execution."
    )


@app.get("/health")
def health():
    return {"service": "apextrade-api", "status": "ok", "execution_mode": "PAPER_ONLY"}


@app.get("/v1/markets", dependencies=[Depends(require_api_key)])
def markets():
    return [
        {"symbol": symbol, "reference_price": str(price), "source": "STATIC_DEVELOPMENT_FIXTURE"}
        for symbol, price in REFERENCE_PRICES.items()
    ]


@app.get("/v1/orders", response_model=list[OrderResult], dependencies=[Depends(require_api_key)])
def list_orders():
    return gateway.list_orders()


@app.post("/v1/orders", response_model=OrderResult, dependencies=[Depends(require_api_key)])
def submit_order(payload: SubmitOrder):
    if not payload.acknowledged_paper_mode:
        raise HTTPException(status_code=400, detail="Paper-mode acknowledgement is required")
    price = REFERENCE_PRICES.get(payload.order.symbol)
    if price is None:
        raise HTTPException(status_code=422, detail="Symbol is not in the development market fixture")
    try:
        return gateway.submit(payload.order, price)
    except (RiskRejected, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/v1/audit-events", dependencies=[Depends(require_api_key)])
def audit_events(limit: int = 100):
    if limit < 1 or limit > 500:
        raise HTTPException(status_code=422, detail="limit must be between 1 and 500")
    return gateway.audit_events(limit)


@app.get("/v1/account", dependencies=[Depends(require_api_key)])
def account():
    return gateway.account_snapshot().model_dump(mode="json")


web_dir = Path(__file__).resolve().parent.parent / "web"
if web_dir.is_dir():
    app.mount("/", StaticFiles(directory=web_dir, html=True), name="terminal")
