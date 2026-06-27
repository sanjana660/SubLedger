from __future__ import annotations

from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_invoice_service
from app.schemas.invoice import InvoiceGenerateRequest, InvoiceRead
from app.services.invoice_service import InvoiceService

router = APIRouter(prefix="/invoices", tags=["invoices"])


@router.post("/generate", response_model=InvoiceRead, status_code=status.HTTP_201_CREATED)
def generate_invoice(payload: InvoiceGenerateRequest, service: InvoiceService = Depends(get_invoice_service)):
    return service.generate_invoice(payload.subscription_id, payload.period_start, payload.period_end)


@router.get("/{invoice_id}", response_model=InvoiceRead)
def get_invoice(invoice_id: int, service: InvoiceService = Depends(get_invoice_service)):
    return service.get_invoice(invoice_id)
