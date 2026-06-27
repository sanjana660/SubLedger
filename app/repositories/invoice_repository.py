from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.enums import InvoiceStatus
from app.models.invoice import Invoice
from app.repositories.base import BaseRepository


class InvoiceRepository(BaseRepository):
    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def create(self, invoice: Invoice) -> Invoice:
        self.session.add(invoice)
        self.session.flush()
        return invoice

    def get_by_id(self, invoice_id: int) -> Invoice | None:
        return self.session.get(Invoice, invoice_id)

    def list_by_customer(self, customer_id: int) -> list[Invoice]:
        statement = select(Invoice).where(Invoice.customer_id == customer_id).order_by(Invoice.id.asc())
        return list(self.session.scalars(statement).all())

    def update_payment_totals(self, invoice: Invoice, amount_paid, status: InvoiceStatus) -> Invoice:
        invoice.amount_paid = amount_paid
        invoice.status = status
        self.session.flush()
        return invoice
