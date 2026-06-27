from __future__ import annotations

from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_invoice_service, get_payment_service
from app.schemas.invoice import InvoiceRead
from app.schemas.payment import PaymentAttemptRead, PaymentRecordRequest
from app.services.payment_service import PaymentService

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("/record", response_model=PaymentAttemptRead, status_code=status.HTTP_201_CREATED)
def record_payment(payload: PaymentRecordRequest, service: PaymentService = Depends(get_payment_service)):
    return service.record_payment(
        invoice_id=payload.invoice_id,
        amount=payload.amount,
        currency=payload.currency,
        status=payload.status,
        provider_reference=payload.provider_reference,
        failure_reason=payload.failure_reason,
    )
