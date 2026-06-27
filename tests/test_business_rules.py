from __future__ import annotations

from decimal import Decimal

from fastapi import status


def create_plan(client, *, name="Starter", price=100, billing_cycle="monthly", currency="USD", status_value="active"):
    response = client.post(
        "/plans",
        json={
            "name": name,
            "description": "starter plan",
            "billing_cycle": billing_cycle,
            "billing_cycle_days": None,
            "price": str(price),
            "currency": currency,
            "status": status_value,
        },
    )
    assert response.status_code == status.HTTP_201_CREATED
    return response.json()


def create_customer(client, *, email="alice@example.com"):
    response = client.post(
        "/customers",
        json={
            "name": "Alice",
            "email": email,
            "company_name": "Acme",
            "status": "active",
        },
    )
    assert response.status_code == status.HTTP_201_CREATED
    return response.json()


def create_subscription(client, customer_id: int, plan_id: int):
    response = client.post(
        "/subscriptions",
        json={"customer_id": customer_id, "plan_id": plan_id, "start_date": "2026-06-01"},
    )
    return response


def test_plan_price_must_be_positive(client):
    response = client.post(
        "/plans",
        json={
            "name": "Invalid",
            "description": "invalid",
            "billing_cycle": "monthly",
            "billing_cycle_days": None,
            "price": "0",
            "currency": "USD",
            "status": "active",
        },
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_customer_email_must_be_unique(client):
    create_customer(client, email="unique@example.com")
    response = client.post(
        "/customers",
        json={
            "name": "Other",
            "email": "unique@example.com",
            "company_name": "Acme",
            "status": "active",
        },
    )

    assert response.status_code == status.HTTP_409_CONFLICT


def test_cannot_subscribe_to_inactive_plan(client):
    plan = create_plan(client)
    customer = create_customer(client)

    deactivate_response = client.patch(f"/plans/{plan['id']}/deactivate")
    assert deactivate_response.status_code == status.HTTP_200_OK

    response = create_subscription(client, customer["id"], plan["id"])

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_duplicate_active_subscription_blocked(client):
    plan = create_plan(client)
    customer = create_customer(client)

    first_response = create_subscription(client, customer["id"], plan["id"])
    second_response = create_subscription(client, customer["id"], plan["id"])

    assert first_response.status_code == status.HTTP_201_CREATED
    assert second_response.status_code == status.HTTP_409_CONFLICT


def test_invoice_generation_uses_plan_price_snapshot(client):
    plan = create_plan(client, price=100)
    customer = create_customer(client)

    subscription_response = create_subscription(client, customer["id"], plan["id"])
    assert subscription_response.status_code == status.HTTP_201_CREATED
    subscription = subscription_response.json()

    invoice_response = client.post(
        "/invoices/generate",
        json={"subscription_id": subscription["id"], "period_start": "2026-06-01", "period_end": "2026-06-30"},
    )
    assert invoice_response.status_code == status.HTTP_201_CREATED
    invoice = invoice_response.json()
    assert Decimal(str(invoice["amount_due"])) == Decimal("100.00")

    update_response = client.patch(
        f"/plans/{plan['id']}",
        json={"price": "200"},
    )
    assert update_response.status_code == status.HTTP_200_OK

    fetched_invoice = client.get(f"/invoices/{invoice['id']}")
    assert fetched_invoice.status_code == status.HTTP_200_OK
    assert Decimal(str(fetched_invoice.json()["amount_due"])) == Decimal("100.00")


def test_payment_recording_rules(client):
    plan = create_plan(client, price=100)
    customer = create_customer(client)
    subscription = create_subscription(client, customer["id"], plan["id"]).json()

    invoice = client.post(
        "/invoices/generate",
        json={"subscription_id": subscription["id"], "period_start": "2026-06-01", "period_end": "2026-06-30"},
    ).json()

    failed_payment = client.post(
        "/payments/record",
        json={
            "invoice_id": invoice["id"],
            "amount": "20.00",
            "currency": "USD",
            "status": "failed",
            "provider_reference": "ref-fail-1",
            "failure_reason": "card declined",
        },
    )
    assert failed_payment.status_code == status.HTTP_201_CREATED

    invoice_after_failed = client.get(f"/invoices/{invoice['id']}").json()
    assert Decimal(str(invoice_after_failed["amount_paid"])) == Decimal("0.00")
    assert invoice_after_failed["status"] == "issued"

    partial_payment = client.post(
        "/payments/record",
        json={
            "invoice_id": invoice["id"],
            "amount": "40.00",
            "currency": "USD",
            "status": "success",
            "provider_reference": "ref-success-1",
        },
    )
    assert partial_payment.status_code == status.HTTP_201_CREATED

    invoice_after_partial = client.get(f"/invoices/{invoice['id']}").json()
    assert Decimal(str(invoice_after_partial["amount_paid"])) == Decimal("40.00")
    assert invoice_after_partial["status"] == "partially_paid"

    overpay_attempt = client.post(
        "/payments/record",
        json={
            "invoice_id": invoice["id"],
            "amount": "70.00",
            "currency": "USD",
            "status": "success",
            "provider_reference": "ref-overpay-1",
        },
    )
    assert overpay_attempt.status_code == status.HTTP_409_CONFLICT

    final_payment = client.post(
        "/payments/record",
        json={
            "invoice_id": invoice["id"],
            "amount": "60.00",
            "currency": "USD",
            "status": "success",
            "provider_reference": "ref-success-2",
        },
    )
    assert final_payment.status_code == status.HTTP_201_CREATED

    invoice_after_final = client.get(f"/invoices/{invoice['id']}").json()
    assert Decimal(str(invoice_after_final["amount_paid"])) == Decimal("100.00")
    assert invoice_after_final["status"] == "paid"
