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

## Development safety
This foundation is not production-ready and must not be used with real money. The paper broker is deterministic and in-memory. Before live trading, implement persistent transactional storage, authenticated access, MFA, secrets management, market-data validation, provider-specific FIX/API adapters, reconciliation, monitoring, disaster recovery, and independent security and execution testing. Live execution must remain disabled until these controls and provider onboarding are complete.

## Local setup
From this directory:
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn apextrade_api.main:app --reload
```

Health: http://127.0.0.1:8000/health
API docs: http://127.0.0.1:8000/docs

Tests:
```bash
pytest
```


CI note: the test runner sets PYTHONPATH to the ApexTrade project root so the local package imports resolve consistently.
