from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_plan_service
from app.core.database import get_db
from app.schemas.plan import PlanCreate, PlanRead, PlanUpdate
from app.services.plan_service import PlanService

router = APIRouter(prefix="/plans", tags=["plans"])


@router.get("", response_model=list[PlanRead])
def list_plans(service: PlanService = Depends(get_plan_service)):
    return service.list_plans()


@router.post("", response_model=PlanRead, status_code=status.HTTP_201_CREATED)
def create_plan(payload: PlanCreate, service: PlanService = Depends(get_plan_service)):
    return service.create_plan(payload)


@router.patch("/{plan_id}", response_model=PlanRead)
def update_plan(plan_id: int, payload: PlanUpdate, service: PlanService = Depends(get_plan_service)):
    return service.update_plan(plan_id, payload)


@router.patch("/{plan_id}/deactivate", response_model=PlanRead)
def deactivate_plan(plan_id: int, service: PlanService = Depends(get_plan_service)):
    return service.deactivate_plan(plan_id)
