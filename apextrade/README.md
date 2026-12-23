# ApexTrade

ApexTrade is a separate proprietary multi-asset trading platform workspace inside this repository. It does not replace SignalPilot.

## Scope
- Personal-use FX and CFD platform: forex, metals, indices and other CFDs.
- Independent trading core, risk controls, execution gateway and terminal.
- Provider adapters are interfaces only until provider contracts, credentials and certification are available.
- Paper execution is the only enabled execution mode in this foundation.

## Architecture
```
Web / Mobile Terminal
        |
   API Gateway
        |
 Account & Session Service
        |
 Trading Core ---- Risk Engine
        |               |
 Order Manager ---- Audit Events
        |
 Execution Gateway
        |
 Provider Adapter Interfaces (future)
        |
 Paper Broker (current)
```

## Storage and safety
Paper orders and the paper account exposure are now persisted transactionally. PostgreSQL is required for production; SQLite is available only for local development. A unique client-order ID prevents duplicate submissions, and a reused ID with a different order payload is rejected. The order insert and exposure update share a database transaction.

This is still not production-ready and must not be used with real money. The current API-key authentication is a temporary development gate, not user authentication. Remaining work includes proper user identity and authorization, MFA, rate limiting, audit trails, migrations, real-time market data validation, full order/position lifecycle, margin and liquidation calculations, provider adapters, reconciliation, monitoring, backup/restore drills, and independent security and execution testing. Live execution must remain disabled until these controls, provider onboarding and legal/regulatory review are complete.

## Local setup
From this directory:
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn apextrade_api.main:app --reload
```

Set `APEXTRADE_API_KEY` and optionally `APEXTRADE_SQLITE_PATH` in your environment. For production, set `APEXTRADE_ENV=production` and provide `APEXTRADE_DATABASE_URL` pointing to PostgreSQL. Startup fails closed if PostgreSQL is not configured.

Health: http://127.0.0.1:8000/health
API docs (development only): http://127.0.0.1:8000/docs

Tests:
```bash
pytest
```
