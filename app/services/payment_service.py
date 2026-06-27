from __future__ import annotations

from decimal import Decimal

from app.core.enums import InvoiceStatus, LedgerEntryType, PaymentStatus
from app.core.errors import ConflictError, NotFoundError, ValidationError
from app.models.payment_attempt import PaymentAttempt
from app.repositories.invoice_repository import InvoiceRepository
from app.repositories.payment_attempt_repository import PaymentAttemptRepository
from app.services.ledger_service import LedgerService


class PaymentService:
    def __init__(
        self,
        invoice_repository: InvoiceRepository,
        payment_attempt_repository: PaymentAttemptRepository,
        ledger_service: LedgerService,
    ) -> None:
        self.invoice_repository = invoice_repository
        self.payment_attempt_repository = payment_attempt_repository
        self.ledger_service = ledger_service

    def record_payment(
        self,
        invoice_id: int,
        amount: Decimal,
        currency: str,
        status: PaymentStatus,
        provider_reference: str,
        failure_reason: str | None = None,
    ) -> PaymentAttempt:
        invoice = self.invoice_repository.get_by_id(invoice_id)
        if invoice is None:
            raise NotFoundError("Invoice not found")
        if amount <= Decimal("0"):
            raise ValidationError("Payment amount must be greater than 0")
        if currency.upper() != invoice.currency.upper():
            raise ValidationError("Payment currency must match invoice currency")

        remaining = Decimal(invoice.amount_due) - Decimal(invoice.amount_paid)
        if status == PaymentStatus.success and amount > remaining:
            raise ConflictError("Successful payment cannot exceed the remaining unpaid amount")

        attempt = PaymentAttempt(
            invoice_id=invoice.id,
            amount=amount,
            currency=currency.upper(),
            status=status,
            provider_reference=provider_reference,
            failure_reason=failure_reason if status == PaymentStatus.failed else None,
        )
        attempt = self.payment_attempt_repository.create(attempt)

        if status == PaymentStatus.failed:
            self.ledger_service.create_entry(
                customer_id=invoice.customer_id,
                invoice_id=invoice.id,
                entry_type=LedgerEntryType.payment_failure,
                amount=amount,
                currency=currency,
                reference_id=f"payment:{attempt.id}",
                description=f"Failed payment attempt {attempt.id} for invoice {invoice.id}",
            )
            return attempt

        new_amount_paid = Decimal(invoice.amount_paid) + amount
        new_status = InvoiceStatus.paid if new_amount_paid == Decimal(invoice.amount_due) else InvoiceStatus.partially_paid
        self.invoice_repository.update_payment_totals(invoice, new_amount_paid, new_status)
        self.ledger_service.create_entry(
            customer_id=invoice.customer_id,
            invoice_id=invoice.id,
            entry_type=LedgerEntryType.payment_success,
            amount=amount,
            currency=currency,
            reference_id=f"payment:{attempt.id}",
            description=f"Successful payment attempt {attempt.id} for invoice {invoice.id}",
        )
        return attempt
