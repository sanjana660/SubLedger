from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import BillingCycle, PlanStatus


class PlanBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    billing_cycle: BillingCycle
    billing_cycle_days: int | None = Field(default=None, ge=1)
    price: Decimal
    currency: str = Field(min_length=3, max_length=3, default="USD")
    status: PlanStatus = PlanStatus.active


class PlanCreate(PlanBase):
    pass


class PlanUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    billing_cycle: BillingCycle | None = None
    billing_cycle_days: int | None = Field(default=None, ge=1)
    price: Decimal | None = None
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    status: PlanStatus | None = None


class PlanRead(PlanBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
