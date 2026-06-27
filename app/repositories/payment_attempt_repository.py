from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.payment_attempt import PaymentAttempt
from app.repositories.base import BaseRepository


class PaymentAttemptRepository(BaseRepository):
    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def create(self, attempt: PaymentAttempt) -> PaymentAttempt:
        self.session.add(attempt)
        self.session.flush()
        return attempt

    def get_by_id(self, payment_attempt_id: int) -> PaymentAttempt | None:
        return self.session.get(PaymentAttempt, payment_attempt_id)

    def list_by_invoice(self, invoice_id: int) -> list[PaymentAttempt]:
        statement = select(PaymentAttempt).where(PaymentAttempt.invoice_id == invoice_id).order_by(PaymentAttempt.id.asc())
        return list(self.session.scalars(statement).all())
