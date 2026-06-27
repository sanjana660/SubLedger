from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.enums import SubscriptionStatus
from app.models.subscription import Subscription
from app.repositories.base import BaseRepository


class SubscriptionRepository(BaseRepository):
    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def create(self, subscription: Subscription) -> Subscription:
        self.session.add(subscription)
        self.session.flush()
        return subscription

    def get_by_id(self, subscription_id: int) -> Subscription | None:
        return self.session.get(Subscription, subscription_id)

    def list(self) -> list[Subscription]:
        statement = select(Subscription).order_by(Subscription.id.asc())
        return list(self.session.scalars(statement).all())

    def get_active_by_customer_and_plan(self, customer_id: int, plan_id: int) -> Subscription | None:
        statement = select(Subscription).where(
            Subscription.customer_id == customer_id,
            Subscription.plan_id == plan_id,
            Subscription.status == SubscriptionStatus.active,
        )
        return self.session.scalars(statement).first()

    def cancel(self, subscription: Subscription) -> Subscription:
        subscription.status = SubscriptionStatus.cancelled
        self.session.flush()
        return subscription

    def activate(self, subscription: Subscription) -> Subscription:
        subscription.status = SubscriptionStatus.active
        self.session.flush()
        return subscription
