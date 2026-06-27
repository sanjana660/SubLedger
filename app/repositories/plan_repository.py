from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.plan import Plan
from app.repositories.base import BaseRepository


class PlanRepository(BaseRepository):
    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def create(self, plan: Plan) -> Plan:
        self.session.add(plan)
        self.session.flush()
        return plan

    def get_by_id(self, plan_id: int) -> Plan | None:
        return self.session.get(Plan, plan_id)

    def list(self) -> list[Plan]:
        statement = select(Plan).order_by(Plan.id.asc())
        return list(self.session.scalars(statement).all())

    def update(self, plan: Plan, **changes) -> Plan:
        for key, value in changes.items():
            setattr(plan, key, value)
        self.session.flush()
        return plan
