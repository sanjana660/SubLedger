from __future__ import annotations

from decimal import Decimal

from app.core.enums import LedgerEntryType
from app.models.ledger_entry import LedgerEntry
from app.repositories.ledger_repository import LedgerRepository


class LedgerService:
    def __init__(self, ledger_repository: LedgerRepository) -> None:
        self.ledger_repository = ledger_repository

    def create_entry(
        self,
        *,
        customer_id: int,
        invoice_id: int,
        entry_type: LedgerEntryType,
        amount: Decimal,
        currency: str,
        reference_id: str,
        description: str,
    ) -> LedgerEntry:
        entry = LedgerEntry(
            customer_id=customer_id,
            invoice_id=invoice_id,
            entry_type=entry_type,
            amount=amount,
            currency=currency.upper(),
            reference_id=reference_id,
            description=description,
        )
        return self.ledger_repository.create(entry)

    def list_customer_ledger(self, customer_id: int) -> list[LedgerEntry]:
        return self.ledger_repository.list_by_customer(customer_id)
