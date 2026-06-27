# SubLedger

SubLedger is a simplified subscription billing backend built to demonstrate low-level design, clear service boundaries, repository-based persistence, and append-only accounting events.

## What this project includes

- Plan management
- Customer management
- Subscription lifecycle
- Invoice generation
- Payment recording
- Append-only ledger history
- Local PostgreSQL with pgAdmin via Docker Compose

## Quick start

### 1. Configure environment

Copy `.env.example` to `.env` and adjust values if needed.

### 2. Run locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the API:

```bash
uvicorn app.main:app --reload
```

Run the tests:

```bash
pytest -q
```

### 3. Run with Docker

```bash
docker compose up --build
```

The compose stack exposes:

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- PostgreSQL: localhost:5432
- pgAdmin: http://localhost:5050

For pgAdmin, connect to the `db` host on port `5432` with the PostgreSQL credentials from `.env`.

## API overview

- `GET /plans`
- `POST /plans`
- `PATCH /plans/{plan_id}`
- `PATCH /plans/{plan_id}/deactivate`
- `GET /customers`
- `GET /customers/{customer_id}`
- `POST /customers`
- `GET /subscriptions`
- `GET /subscriptions/{subscription_id}`
- `POST /subscriptions`
- `PATCH /subscriptions/{subscription_id}/cancel`
- `PATCH /subscriptions/{subscription_id}/activate`
- `POST /invoices/generate`
- `GET /invoices/{invoice_id}`
- `POST /payments/record`
- `GET /customers/{customer_id}/ledger`

## Assumptions

- A plan is the source of truth for invoice amount at invoice generation time.
- Monthly, quarterly, and yearly billing cycles are supported through calendar-aware periods.
- Custom billing cycles use `billing_cycle_days` on the plan.
- Ledger entries are never updated or deleted after creation.
- Payments are recorded as attempts, and only successful attempts update invoice totals.

## Limitations

- No authentication or RBAC.
- No external payment gateway integration.
- No tax calculation.
- No frontend UI.
- No Alembic migrations are included; the app uses SQLAlchemy table creation on startup for this assignment.

## Design doc

See [DESIGN.md](DESIGN.md) for the LLD, entity model, service/repository responsibility tables, and core workflows.