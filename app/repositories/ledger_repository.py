from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.ledger_entry import LedgerEntry
from app.repositories.base import BaseRepository


class LedgerRepository(BaseRepository):
    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def create(self, entry: LedgerEntry) -> LedgerEntry:
        self.session.add(entry)
        self.session.flush()
        return entry

    def list_by_customer(self, customer_id: int) -> list[LedgerEntry]:
        statement = select(LedgerEntry).where(LedgerEntry.customer_id == customer_id).order_by(LedgerEntry.created_at.asc())
        return list(self.session.scalars(statement).all())

    def list_by_invoice(self, invoice_id: int) -> list[LedgerEntry]:
        statement = select(LedgerEntry).where(LedgerEntry.invoice_id == invoice_id).order_by(LedgerEntry.created_at.asc())
        return list(self.session.scalars(statement).all())
