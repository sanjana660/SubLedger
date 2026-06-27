from __future__ import annotations

from decimal import Decimal

from app.core.enums import BillingCycle, PlanStatus
from app.core.errors import ConflictError, NotFoundError, ValidationError
from app.models.plan import Plan
from app.repositories.plan_repository import PlanRepository
from app.schemas.plan import PlanCreate, PlanUpdate


class PlanService:
    def __init__(self, plan_repository: PlanRepository) -> None:
        self.plan_repository = plan_repository

    def create_plan(self, payload: PlanCreate) -> Plan:
        self._validate(payload.price, payload.billing_cycle, payload.billing_cycle_days)
        if payload.price <= Decimal("0"):
            raise ValidationError("Plan price must be greater than 0")
        plan = Plan(
            name=payload.name,
            description=payload.description,
            billing_cycle=payload.billing_cycle,
            billing_cycle_days=payload.billing_cycle_days,
            price=payload.price,
            currency=payload.currency.upper(),
            status=payload.status,
        )
        return self.plan_repository.create(plan)

    def update_plan(self, plan_id: int, payload: PlanUpdate) -> Plan:
        plan = self._get_plan(plan_id)
        data = payload.model_dump(exclude_unset=True)
        if "price" in data and data["price"] is not None and data["price"] <= Decimal("0"):
            raise ValidationError("Plan price must be greater than 0")
        if "billing_cycle" in data or "billing_cycle_days" in data:
            billing_cycle = data.get("billing_cycle", plan.billing_cycle)
            billing_cycle_days = data.get("billing_cycle_days", plan.billing_cycle_days)
            self._validate(plan.price if data.get("price") is None else data["price"], billing_cycle, billing_cycle_days)
        if "currency" in data and data["currency"] is not None:
            data["currency"] = data["currency"].upper()
        return self.plan_repository.update(plan, **data)

    def list_plans(self) -> list[Plan]:
        return self.plan_repository.list()

    def deactivate_plan(self, plan_id: int) -> Plan:
        plan = self._get_plan(plan_id)
        plan.status = PlanStatus.inactive
        return self.plan_repository.update(plan, status=PlanStatus.inactive)

    def _get_plan(self, plan_id: int) -> Plan:
        plan = self.plan_repository.get_by_id(plan_id)
        if plan is None:
            raise NotFoundError("Plan not found")
        return plan

    def _validate(self, price, billing_cycle: BillingCycle, billing_cycle_days: int | None) -> None:
        if price is None or Decimal(price) <= Decimal("0"):
            raise ValidationError("Plan price must be greater than 0")
        if billing_cycle == BillingCycle.custom and (billing_cycle_days is None or billing_cycle_days <= 0):
            raise ValidationError("Custom billing cycles require billing_cycle_days")
