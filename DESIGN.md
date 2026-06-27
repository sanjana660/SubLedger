# SubLedger Low-Level Design

## Entity relationship diagram

```mermaid
erDiagram
    PLAN ||--o{ SUBSCRIPTION : has
    CUSTOMER ||--o{ SUBSCRIPTION : owns
    SUBSCRIPTION ||--o{ INVOICE : generates
    INVOICE ||--o{ PAYMENT_ATTEMPT : records
    CUSTOMER ||--o{ LEDGER_ENTRY : receives
    INVOICE ||--o{ LEDGER_ENTRY : references

    PLAN {
        int id
        string name
        string description
        string billing_cycle
        int billing_cycle_days
        decimal price
        string currency
        string status
        datetime created_at
        datetime updated_at
    }

    CUSTOMER {
        int id
        string name
        string email
        string company_name
        string status
        datetime created_at
    }

    SUBSCRIPTION {
        int id
        int customer_id
        int plan_id
        string status
        date start_date
        date current_period_start
        date current_period_end
        datetime cancelled_at
    }

    INVOICE {
        int id
        int subscription_id
        int customer_id
        decimal amount_due
        decimal amount_paid
        string currency
        string status
        date period_start
        date period_end
        date due_date
        datetime created_at
    }

    PAYMENT_ATTEMPT {
        int id
        int invoice_id
        decimal amount
        string currency
        string status
        string provider_reference
        string failure_reason
        datetime created_at
    }

    LEDGER_ENTRY {
        int id
        int customer_id
        int invoice_id
        string entry_type
        decimal amount
        string currency
        string reference_id
        string description
        datetime created_at
    }
```

## Why the design looks this way

The codebase uses the Repository Pattern to isolate SQLAlchemy read/write logic and the Service Layer Pattern to keep business workflows out of routes. Routes only parse requests and return responses. Repositories only persist and query data. Services own validation, orchestration, and cross-entity rules.

## Service responsibility table

| Service | Owns | Does not own |
| --- | --- | --- |
| PlanService | Validate price, cycle, currency, status changes, create/update/deactivate plans | HTTP parsing, SQLAlchemy query construction, route registration |
| CustomerService | Create customers, enforce unique email, list and fetch customer profiles | Ledger logic, invoice creation, route handling |
| SubscriptionService | Create/cancel/activate subscriptions, block invalid duplicates, enforce active-plan checks | Payment recording, ledger persistence, invoice math |
| InvoiceService | Generate invoices, calculate amount_due, determine billing period and status | Customer email validation, payment attempt persistence |
| PaymentService | Record payment attempts, validate payment amount, update invoice totals on success | Plan lifecycle, subscription lifecycle, route handling |
| LedgerService | Create append-only ledger entries and fetch customer ledger history | Updating or deleting entries, invoice lifecycle, payment validation |

## Repository responsibility table

| Repository | Reads/Writes | Common methods |
| --- | --- | --- |
| PlanRepository | Plan | create, get_by_id, list, update, deactivate |
| CustomerRepository | Customer | create, get_by_id, get_by_email, list |
| SubscriptionRepository | Subscription | create, get_by_id, list, get_active_by_customer_and_plan, cancel, activate |
| InvoiceRepository | Invoice | create, get_by_id, list_by_customer, update_payment_totals |
| PaymentAttemptRepository | PaymentAttempt | create, get_by_id, list_by_invoice |
| LedgerRepository | LedgerEntry | create, list_by_customer, list_by_invoice |

## Business rule ownership

| Rule | Where it lives |
| --- | --- |
| Plan price must be greater than 0 | Plan schema and PlanService |
| Customer email must be unique | CustomerService plus database unique constraint |
| Subscription cannot use an inactive plan | SubscriptionService |
| Customer cannot have two active subscriptions to the same plan | SubscriptionService plus SubscriptionRepository plus unique constraint on `(customer_id, plan_id, status)` |
| Invoice amount_due comes from plan price at generation time | InvoiceService |
| Successful payment cannot exceed remaining unpaid amount | PaymentService |
| Failed payment must not increase amount_paid | PaymentService and InvoiceRepository |
| Ledger entries are append-only | LedgerService and LedgerRepository |
| Ledger entries must be traceable through reference_id | LedgerService |

## Invoice generation flow

1. Route receives `subscription_id` and optional billing period.
2. `InvoiceService` fetches the subscription from `SubscriptionRepository`.
3. The service verifies that the subscription exists and is active.
4. `InvoiceService` loads the plan and reads the current plan price.
5. The service calculates `amount_due`, billing period, and due date.
6. `InvoiceRepository` creates the invoice with `issued` status.
7. `LedgerService` stores an `invoice_created` ledger entry.
8. The route returns the created invoice.

## Payment recording flow

1. Route receives `invoice_id`, `amount`, `currency`, `status`, `provider_reference`, and optional `failure_reason`.
2. `PaymentService` fetches the invoice from `InvoiceRepository`.
3. The service validates invoice existence, payment amount, and currency.
4. `PaymentAttemptRepository` stores the payment attempt.
5. If the payment failed, invoice totals stay unchanged.
6. If the payment succeeded, invoice totals and status are updated.
7. `LedgerService` stores a `payment_success` or `payment_failure` entry.
8. The route returns the payment attempt and updated invoice state.

## Added field decisions

- `Plan.billing_cycle_days` supports custom billing cycles without adding a separate table.
- `Invoice.amount_paid` is stored on the invoice so the remaining balance is easy to compute.
- `LedgerEntry.reference_id` makes every ledger event traceable back to a source record.