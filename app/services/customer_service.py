from __future__ import annotations

from app.core.errors import ConflictError, NotFoundError
from app.models.customer import Customer
from app.repositories.customer_repository import CustomerRepository
from app.schemas.customer import CustomerCreate


class CustomerService:
    def __init__(self, customer_repository: CustomerRepository) -> None:
        self.customer_repository = customer_repository

    def create_customer(self, payload: CustomerCreate) -> Customer:
        email = str(payload.email).strip().lower()
        if self.customer_repository.get_by_email(email) is not None:
            raise ConflictError("Customer email must be unique")
        customer = Customer(
            name=payload.name,
            email=email,
            company_name=payload.company_name,
            status=payload.status,
        )
        return self.customer_repository.create(customer)

    def list_customers(self) -> list[Customer]:
        return self.customer_repository.list()

    def get_customer(self, customer_id: int) -> Customer:
        customer = self.customer_repository.get_by_id(customer_id)
        if customer is None:
            raise NotFoundError("Customer not found")
        return customer
