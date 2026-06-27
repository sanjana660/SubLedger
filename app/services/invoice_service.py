from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

from app.core.enums import InvoiceStatus, LedgerEntryType, SubscriptionStatus
from app.core.errors import NotFoundError, ValidationError
from app.models.invoice import Invoice
from app.repositories.invoice_repository import InvoiceRepository
from app.repositories.plan_repository import PlanRepository
from app.repositories.subscription_repository import SubscriptionRepository
from app.services.ledger_service import LedgerService


class InvoiceService:
    def __init__(
        self,
        subscription_repository: SubscriptionRepository,
        plan_repository: PlanRepository,
        invoice_repository: InvoiceRepository,
        ledger_service: LedgerService,
    ) -> None:
        self.subscription_repository = subscription_repository
        self.plan_repository = plan_repository
        self.invoice_repository = invoice_repository
        self.ledger_service = ledger_service

    def generate_invoice(self, subscription_id: int, period_start: date | None = None, period_end: date | None = None) -> Invoice:
        subscription = self.subscription_repository.get_by_id(subscription_id)
        if subscription is None:
            raise NotFoundError("Subscription not found")
        if subscription.status != SubscriptionStatus.active:
            raise ValidationError("Invoice can only be generated for active subscriptions")

        plan = self.plan_repository.get_by_id(subscription.plan_id)
        if plan is None:
            raise NotFoundError("Plan not found")

        invoice_period_start = period_start or subscription.current_period_start
        invoice_period_end = period_end or subscription.current_period_end
        if invoice_period_end < invoice_period_start:
            raise ValidationError("period_end cannot be earlier than period_start")

        amount_due = Decimal(plan.price)
        invoice = Invoice(
            subscription_id=subscription.id,
            customer_id=subscription.customer_id,
            amount_due=amount_due,
            amount_paid=Decimal("0.00"),
            currency=plan.currency.upper(),
            status=InvoiceStatus.issued,
            period_start=invoice_period_start,
            period_end=invoice_period_end,
            due_date=invoice_period_end + timedelta(days=14),
        )
        invoice = self.invoice_repository.create(invoice)
        self.ledger_service.create_entry(
            customer_id=invoice.customer_id,
            invoice_id=invoice.id,
            entry_type=LedgerEntryType.invoice_created,
            amount=invoice.amount_due,
            currency=invoice.currency,
            reference_id=f"invoice:{invoice.id}",
            description=f"Invoice {invoice.id} created for subscription {subscription.id}",
        )
        return invoice

    def get_invoice(self, invoice_id: int) -> Invoice:
        invoice = self.invoice_repository.get_by_id(invoice_id)
        if invoice is None:
            raise NotFoundError("Invoice not found")
        return invoice
