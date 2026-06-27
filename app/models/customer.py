from __future__ import annotations

from sqlalchemy import Column, DateTime, Enum, Integer, String, func
from sqlalchemy.orm import relationship

from app.core.enums import CustomerStatus
from app.db.base import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False, unique=True, index=True)
    company_name = Column(String(255), nullable=True)
    status = Column(Enum(CustomerStatus, name="customer_status"), nullable=False, default=CustomerStatus.active)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    subscriptions = relationship("Subscription", back_populates="customer")
    ledger_entries = relationship("LedgerEntry", back_populates="customer")
    invoices = relationship("Invoice", back_populates="customer")
