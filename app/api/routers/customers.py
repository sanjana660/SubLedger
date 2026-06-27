from __future__ import annotations

from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_customer_service, get_ledger_service
from app.schemas.customer import CustomerCreate, CustomerRead
from app.schemas.ledger import LedgerEntryRead
from app.services.customer_service import CustomerService
from app.services.ledger_service import LedgerService

router = APIRouter(prefix="/customers", tags=["customers"])


@router.get("", response_model=list[CustomerRead])
def list_customers(service: CustomerService = Depends(get_customer_service)):
    return service.list_customers()


@router.get("/{customer_id}", response_model=CustomerRead)
def get_customer(customer_id: int, service: CustomerService = Depends(get_customer_service)):
    return service.get_customer(customer_id)


@router.post("", response_model=CustomerRead, status_code=status.HTTP_201_CREATED)
def create_customer(payload: CustomerCreate, service: CustomerService = Depends(get_customer_service)):
    return service.create_customer(payload)


@router.get("/{customer_id}/ledger", response_model=list[LedgerEntryRead])
def get_customer_ledger(customer_id: int, service: LedgerService = Depends(get_ledger_service)):
    return service.list_customer_ledger(customer_id)
