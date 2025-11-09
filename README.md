# VORTEX Marketplace Backend

Production-ready backend skeleton for the **VORTEX Marketplace** Telegram-first P2P gaming goods platform.

## Features

- **FastAPI** HTTP API with JWT auth, documented endpoints, and structured error codes (`E_GAME_TOS_RESTRICTED`, `E_PAYMENT_FAILED`, `E_ESCROW_STATE`, `E_RATE_LIMIT`).
- **Aiogram v3** Telegram bot skeleton supporting `/start` and `/list` commands with clean FSM-ready dispatcher.
- **Escrow engine** with explicit state machine, wallet journal hooks, and game policy enforcement per official ToS.
- **Game integrations layer** with adapters for Steam, Epic, Battle.net, Riot (restricted), and Stub manual flow.
- **Payment abstraction** with card provider implementation and feature-flagged crypto provider.
- **Celery** task queue bootstrap for dispute monitoring and SLA timers.
- **PostgreSQL persistence** powered by SQLAlchemy 2.0 models, async sessions, and Alembic migrations.
- **Testing** via `pytest` with coverage on escrow, payments, and ToS guardrails.
- **Observability ready** structure with structured logging, Prometheus hooks, Sentry integration points, and correlation IDs.
- **Docker Compose** layout for API, bot, worker, PostgreSQL, Redis, Prometheus, Grafana, and supporting services.

## Project layout

```
app/
  api/            FastAPI routers
  bot/            Aiogram bot entrypoints
  core/           Settings, logging, security, database bootstrap
  domain/         Business entities, state machines, integrations
  repos/          Repository adapters for PostgreSQL persistence
  schemas/        Pydantic request/response models
  services/       Application services (games, orders, payments)
  tasks/          Celery tasks
  tests/          Pytest test-suite
```

## Getting started

1. Copy `.env.example` to `.env` and adjust secrets (JWT secret, Telegram token, DSNs, feature flags).
2. Install dependencies via Poetry or `pip install -r requirements.txt` (generate from `poetry export` if needed).
3. Run `make up` to start the full docker-compose stack (API, bot, Celery, PostgreSQL, Redis, Prometheus, Grafana).
4. Run database migrations with `alembic upgrade head` to apply the core schema.
5. Seed baseline data via `make seed` or the provided seed script once connected to PostgreSQL.
6. Execute `make lint` and `make test` to ensure code quality and coverage compliance (≥80% on critical flows).

## Business policies & compliance

- Game adapters only use official/documented APIs and enforce ToS restrictions. Restricted titles (e.g., Riot) return `E_GAME_TOS_RESTRICTED` with human-readable reasoning, logged for audit.
- Escrow flow: `CREATED → PAID → IN_TRANSFER → DELIVERED → COMPLETED`, with dispute/ refund branches. Each transition must emit audit events and respect idempotency when backing services are wired.
- Payments: fees ≤10% per trade + 1–2% deposit/withdraw processing. Feature flags allow zero-fee promos, crypto payments, and new game enablement.
- Security: JWT auth backed by Telegram Login Widget, optional 2FA via phone OTP, RBAC roles, AML/KYC levels controlling wallet limits, and structured audit logs.
- Observability: integrate Prometheus metrics, Sentry, and JSON logs into your deployment pipeline. Included Compose targets for Prometheus/Grafana bootstrapping.

## Telegram bot UX outline

Commands to implement in subsequent sprints:
- `/sell` wizard → game → category → price → attributes → preview → publish
- `/buy` browse listings, confirm, pay, track escrow
- `/orders` stateful tracking with inline updates
- `/balance`, `/deposit`, `/withdraw`, `/support`
- Dispute handling flows with evidence collection and SLA timers

## Testing

```
poetry run pytest
```

The suite covers the escrow state machine, payment providers, and ToS restrictions. Extend with integration and end-to-end tests as persistence and adapters are connected.

## Roadmap

- Implement Telegram webhook handling (ngrok/localtunnel for local dev) and admin/support tooling.
- Expand Celery tasks for SLA enforcement, loyalty, and risk scoring.
- Harden RBAC, KYC tiers, and anti-fraud scoring.
- Publish OpenAPI schema and API client SDKs for partner integrations.

## Admin & Operations

- Dispute resolution: support staff escalate via audit logs, apply refunds/releases, and update evidence references.
- Feature flags: manage via `feature_flags` table or config service to roll out new games, discounts, or crypto module safely.
- Monitoring: alert on 5xx spikes, stuck orders, payment anomalies, and fraud spikes. Track conversion funnel, dispute rates, MTTR via Prometheus/Grafana dashboards.

## Licensing

© VORTEX Marketplace. All rights reserved.
