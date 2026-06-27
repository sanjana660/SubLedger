from __future__ import annotations

from datetime import date
from decimal import Decimal

from app.core.enums import BillingCycle, PlanStatus, SubscriptionStatus
from app.core.errors import ConflictError, NotFoundError, ValidationError
from app.models.subscription import Subscription
from app.repositories.customer_repository import CustomerRepository
from app.repositories.plan_repository import PlanRepository
from app.repositories.subscription_repository import SubscriptionRepository
from app.services.common import month_add, utcnow


class SubscriptionService:
    def __init__(
        self,
        subscription_repository: SubscriptionRepository,
        customer_repository: CustomerRepository,
        plan_repository: PlanRepository,
    ) -> None:
        self.subscription_repository = subscription_repository
        self.customer_repository = customer_repository
        self.plan_repository = plan_repository

    def create_subscription(self, customer_id: int, plan_id: int, start_date: date | None = None) -> Subscription:
        customer = self.customer_repository.get_by_id(customer_id)
        if customer is None:
            raise NotFoundError("Customer not found")

        plan = self.plan_repository.get_by_id(plan_id)
        if plan is None:
            raise NotFoundError("Plan not found")
        if plan.status != PlanStatus.active:
            raise ValidationError("A subscription cannot be created for an inactive plan")

        if self.subscription_repository.get_active_by_customer_and_plan(customer_id, plan_id) is not None:
            raise ConflictError("Customer already has an active subscription to this plan")

        start = start_date or date.today()
        period_end = self._calculate_period_end(start, plan.billing_cycle, plan.billing_cycle_days)
        subscription = Subscription(
            customer_id=customer_id,
            plan_id=plan_id,
            status=SubscriptionStatus.active,
            start_date=start,
            current_period_start=start,
            current_period_end=period_end,
            cancelled_at=None,
        )
        return self.subscription_repository.create(subscription)

    def list_subscriptions(self) -> list[Subscription]:
        return self.subscription_repository.list()

    def get_subscription(self, subscription_id: int) -> Subscription:
        subscription = self.subscription_repository.get_by_id(subscription_id)
        if subscription is None:
            raise NotFoundError("Subscription not found")
        return subscription

    def cancel_subscription(self, subscription_id: int) -> Subscription:
        subscription = self.get_subscription(subscription_id)
        subscription.cancelled_at = utcnow()
        return self.subscription_repository.cancel(subscription)

    def activate_subscription(self, subscription_id: int, start_date: date | None = None) -> Subscription:
        subscription = self.get_subscription(subscription_id)
        plan = self.plan_repository.get_by_id(subscription.plan_id)
        if plan is None:
            raise NotFoundError("Plan not found")
        if plan.status != PlanStatus.active:
            raise ValidationError("A subscription cannot be activated for an inactive plan")
        active_same_plan = self.subscription_repository.get_active_by_customer_and_plan(subscription.customer_id, subscription.plan_id)
        if active_same_plan is not None and active_same_plan.id != subscription.id:
            raise ConflictError("Customer already has an active subscription to this plan")
        start = start_date or date.today()
        subscription.start_date = start
        subscription.current_period_start = start
        subscription.current_period_end = self._calculate_period_end(start, plan.billing_cycle, plan.billing_cycle_days)
        subscription.cancelled_at = None
        return self.subscription_repository.activate(subscription)

    def _calculate_period_end(self, start_date: date, billing_cycle: BillingCycle, billing_cycle_days: int | None) -> date:
        if billing_cycle == BillingCycle.monthly:
            return month_add(start_date, 1)
        if billing_cycle == BillingCycle.quarterly:
            return month_add(start_date, 3)
        if billing_cycle == BillingCycle.yearly:
            return month_add(start_date, 12)
        if billing_cycle == BillingCycle.custom:
            if billing_cycle_days is None:
                raise ValidationError("Custom billing cycles require billing_cycle_days")
            return date.fromordinal(start_date.toordinal() + billing_cycle_days)
        raise ValidationError("Unsupported billing cycle")
