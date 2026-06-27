from __future__ import annotations

from enum import Enum


class BillingCycle(str, Enum):
    monthly = "monthly"
    quarterly = "quarterly"
    yearly = "yearly"
    custom = "custom"


class PlanStatus(str, Enum):
    active = "active"
    inactive = "inactive"


class CustomerStatus(str, Enum):
    active = "active"
    inactive = "inactive"


class SubscriptionStatus(str, Enum):
    active = "active"
    cancelled = "cancelled"


class InvoiceStatus(str, Enum):
    draft = "draft"
    issued = "issued"
    partially_paid = "partially_paid"
    paid = "paid"
    overdue = "overdue"
    void = "void"


class PaymentStatus(str, Enum):
    success = "success"
    failed = "failed"


class LedgerEntryType(str, Enum):
    invoice_created = "invoice_created"
    payment_success = "payment_success"
    payment_failure = "payment_failure"
