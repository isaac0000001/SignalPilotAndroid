# ApexTrade production-readiness gates

## Release status: NOT APPROVED FOR LIVE TRADING
This repository contains a paper-only foundation. It does not connect to brokers or liquidity providers and must not be used to place real-money orders.

## Implemented
- Separate project namespace under `apextrade/`; SignalPilot source paths are not replaced.
- Decimal-based order and account domain types and basic notional/daily-loss risk checks.
- Paper execution gateway with strict idempotency payload matching.
- API-key gate for market, order and account endpoints; public health endpoint only.
- Container runs as a non-root user.
- GitHub Actions test workflow.

## Blocking requirements
1. PostgreSQL transactional persistence, migrations, durable order/position/ledger records, unique idempotency constraints and tested backup/restore.
2. Full authentication, MFA, session revocation, account-level authorization, rate limiting, secret rotation and security review. The current API key is only a temporary service gate.
3. Complete order lifecycle, partial fills, cancellations, position netting/hedging, P&L, fees, swaps, margin and liquidation calculations.
4. Validated live market data, stale/outlier detection, instrument specifications, trading sessions and price precision. Current prices are static development fixtures.
5. Stop-loss/take-profit monitoring and trigger execution, including gap and slippage tests. These instructions are not currently triggered.
6. Provider-specific FIX/API adapters after agreements, specifications, test environments and credentials are supplied; provider certification and reconciliation.
7. Structured logs, metrics, traces, alerting, incident response, disaster recovery and load/fault-injection testing.
8. Frontend, mobile, accessibility and browser security testing; dependency/container scanning, SBOM and release signing.
9. Legal/regulatory review for the operating jurisdiction and product model before any customer-facing or live-money operation.
10. Separate approval and controlled feature flag for live execution. No live adapter or live flag exists in this codebase.

## Deployment guardrails
- Never deploy with a blank API key; keep it in the host secret manager, not source control.
- Restrict network access and use TLS at a trusted ingress.
- Do not expose publicly until full authentication, authorization, rate limits and monitoring are implemented.
- Keep paper mode as the only execution mode.
