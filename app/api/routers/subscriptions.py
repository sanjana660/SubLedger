from __future__ import annotations

from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_subscription_service
from app.schemas.subscription import SubscriptionActivateRequest, SubscriptionCreate, SubscriptionRead
from app.services.subscription_service import SubscriptionService

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])


@router.get("", response_model=list[SubscriptionRead])
def list_subscriptions(service: SubscriptionService = Depends(get_subscription_service)):
    return service.list_subscriptions()


@router.get("/{subscription_id}", response_model=SubscriptionRead)
def get_subscription(subscription_id: int, service: SubscriptionService = Depends(get_subscription_service)):
    return service.get_subscription(subscription_id)


@router.post("", response_model=SubscriptionRead, status_code=status.HTTP_201_CREATED)
def create_subscription(payload: SubscriptionCreate, service: SubscriptionService = Depends(get_subscription_service)):
    return service.create_subscription(payload.customer_id, payload.plan_id, payload.start_date)


@router.patch("/{subscription_id}/cancel", response_model=SubscriptionRead)
def cancel_subscription(subscription_id: int, service: SubscriptionService = Depends(get_subscription_service)):
    return service.cancel_subscription(subscription_id)


@router.patch("/{subscription_id}/activate", response_model=SubscriptionRead)
def activate_subscription(
    subscription_id: int,
    payload: SubscriptionActivateRequest,
    service: SubscriptionService = Depends(get_subscription_service),
):
    return service.activate_subscription(subscription_id, payload.start_date)
