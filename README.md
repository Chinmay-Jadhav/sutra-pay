# Sutra Pay

A backend simulator of India's UPI payment infrastructure, built to explore the systems engineering behind real-time payment networks. Models the three-party UPI architecture — Payer PSP, NPCI switch, and Bank — as separate modules with a full transaction lifecycle, double-entry ledger, and async payment processing.

> **Status:** 🚧 Active Development — schema complete, payment flow in progress

---

## Why This Project

UPI processes over 10 billion transactions monthly across a federated network of PSPs, banks, and a central switch (NPCI). The engineering challenges — distributed transaction correctness, idempotency, timeout-based reversals, and reconciliation — are the same problems every serious Fintech backend solves.

This project implements those patterns from scratch:

- A **state machine** with valid/invalid transition guards on every transaction
- **Exactly-once semantics** via idempotency keys — duplicate payment requests return the same result
- **Outbox pattern** for reliable Celery task dispatch — survives app crashes between DB commit and task enqueue
- **Timeout-based reversals** — transactions that exceed 30s trigger compensating debits via Celery Beat
- **Append-only double-entry ledger** — balances derived from immutable entries, never stored state

---

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│   Payer PSP     │────▶│   NPCI Switch    │────▶│  Beneficiary     │
│  /psp/pay       │◀────│  (stateless      │◀────│  Bank Module     │
│                 │     │   router)        │     │                  │
└─────────────────┘     └──────────────────┘     └──────────────────┘
        │                        │                        │
        └────────────────────────┴────────────────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │      PostgreSQL          │
                    │  users, bank_accounts,  │
                    │  vpas, transactions,    │
                    │  ledger_entries         │
                    └────────────┬────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │   Celery + Redis         │
                    │  async bank responses,  │
                    │  timeout reversals,     │
                    │  reconciliation jobs    │
                    └─────────────────────────┘
```

All three UPI parties are implemented as separate FastAPI routers within a single monolith — the correct starting point before any microservices split.

---

## Transaction Lifecycle

```
INITIATED ──▶ PENDING ──▶ COMPLETED
                  │
                  ├──▶ FAILED
                  │
                  └──▶ TIMEOUT ──▶ REVERSED
```

Every state transition is guarded — invalid transitions (e.g. `COMPLETED → PENDING`) raise errors at the service layer. The `timeout_at` timestamp is set at initiation (`initiated_at + 30s`) and polled by a Celery Beat worker that triggers compensating reversals.

---

## Database Schema

Five core tables with referential integrity enforced at the DB layer:

| Table | Purpose |
|---|---|
| `users` | Payers and payees with KYC state |
| `bank_accounts` | Linked accounts with balance + non-negative constraint |
| `vpas` | VPA-to-account mapping (`chinmay@icici`) |
| `transactions` | Full state machine with timeout and reversal tracking |
| `ledger_entries` | Append-only double-entry log with `balance_before`/`balance_after` |

Design decisions:
- All primary keys are UUIDs — non-guessable, safe for distributed ID generation
- Status fields use Postgres native enums — invalid states rejected at DB layer
- `balance >= 0` enforced via `CheckConstraint` — overdrafts impossible at DB level
- `reversal_transaction_id` self-references `transactions` — reversal chain is queryable

---

## Patterns Implemented

### Outbox Pattern
Celery tasks are not dispatched directly after a DB commit. Instead, an `outbox_events` table is written atomically with the transaction record. A separate relay worker polls and dispatches, guaranteeing at-least-once delivery even if the app crashes mid-flight.

### Saga Pattern (Choreography)
Multi-step payment flow (debit → route → credit) uses compensating transactions rather than distributed locks. If the credit leg fails, a reversal debit is issued. No 2PC, no global locks.

### Idempotency Keys
Every `POST /psp/pay` request requires an idempotency key. Duplicate requests within the TTL window return the original response without re-processing.

### Reconciliation Job
A Celery Beat job runs periodically, scanning for transactions stuck in `PENDING` beyond `timeout_at` and initiating reversals. Produces a reconciliation report of any balance discrepancies.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.13 |
| Framework | FastAPI |
| Database | PostgreSQL 15 |
| ORM | SQLAlchemy 2.0 (async) |
| Migrations | Alembic |
| Task Queue | Celery |
| Broker / Cache | Redis |
| Dependency Management | uv |

---

## Project Structure

```
sutra-pay/
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── enums.py
│   ├── schemas.py
│   ├── routers/
│   │   ├── psp.py        # payment initiation endpoints
│   │   ├── npci.py       # routing and orchestration
│   │   └── bank.py       # debit/credit execution
│   ├── services/
│   │   ├── transaction.py
│   │   ├── ledger.py
│   │   └── vpa.py
│   └── tasks.py          # Celery tasks
├── alembic/
├── tests/
├── seed.py
├── docker-compose.yml
└── .env.example
```

---

## Running Locally

**Prerequisites:** Docker, Python 3.13, uv

```bash
# Clone
git clone https://github.com/Chinmay-Jadhav/sutra-pay.git
cd sutra-pay

# Install dependencies
uv sync

# Configure environment
cp .env.example .env

# Start Postgres + Redis
docker-compose up -d

# Run migrations
alembic upgrade head

# Seed test data
uv run python seed.py

# Start server
uv run uvicorn app.main:app --reload
```

---

## API Overview

```
POST /psp/pay              # initiate a UPI payment
GET  /psp/txn/{txn_id}    # check transaction status
POST /psp/collect          # raise a collect request (pull flow)
GET  /bank/balance/{vpa}   # check account balance
GET  /admin/reconcile      # trigger reconciliation report
```

Full API docs available at `/docs` after starting the server.

---

## Development Progress

- [x] PostgreSQL schema — 5 tables, UUID PKs, Postgres enums, check constraints
- [x] SQLAlchemy 2.0 async models
- [x] Alembic migrations
- [ ] Seed data
- [ ] Repository layer
- [ ] Service layer — VPA resolution, balance checks
- [ ] `POST /psp/pay` — synchronous happy path
- [ ] Transaction state machine with guard clauses
- [ ] Idempotency key middleware
- [ ] Celery + Redis setup
- [ ] Async bank response simulation
- [ ] Outbox pattern for reliable task dispatch
- [ ] Timeout-based reversal via Celery Beat
- [ ] Saga compensating transactions
- [ ] Reconciliation job
- [ ] Test suite (pytest + httpx)

---

## Learning Objectives

This project is explicitly educational. The goal is to understand:

- How distributed transaction correctness is achieved without 2PC
- Why idempotency is non-negotiable in payment APIs
- How the outbox pattern eliminates the dual-write problem
- Why append-only ledgers are more reliable than mutable balance fields
- How timeout-based state machines handle async bank failures

These are the same problems solved by PhonePe, Razorpay, and Paytm's backend engineering teams.

---

## References

- NPCI UPI API and Technical Specification v2.0
- NPCI UPI Overview — ADB / NPCI International
- Brandur Leach — [Transactionally Staged Job Drains](https://brandur.org/job-drain)
- Brandur Leach — [Idempotency Keys](https://brandur.org/idempotency-keys)
- Martin Kleppmann — Designing Data-Intensive Applications (Ch. 7, 9)
- Stripe Engineering Blog — Designing robust APIs with idempotency
- PhonePe Engineering Blog — tech.phonepe.com
- Razorpay Engineering Blog — engineering.razorpay.com

---

*Built by [Chinmay Jadhav](https://github.com/Chinmay-Jadhav) as a Fintech backend deep-dive.*