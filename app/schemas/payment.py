from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import PaymentStatus


class PaymentRecordRequest(BaseModel):
    invoice_id: int = Field(gt=0)
    amount: Decimal
    currency: str = Field(min_length=3, max_length=3)
    status: PaymentStatus
    provider_reference: str = Field(min_length=1, max_length=255)
    failure_reason: str | None = None


class PaymentAttemptRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    invoice_id: int
    amount: Decimal
    currency: str
    status: PaymentStatus
    provider_reference: str
    failure_reason: str | None
    created_at: datetime
