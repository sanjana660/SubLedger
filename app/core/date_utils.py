from __future__ import annotations

import calendar
from datetime import date, timedelta

from app.core.enums import BillingCycle


def add_billing_period(start_date: date, billing_cycle: BillingCycle, billing_cycle_days: int | None) -> date:
    if billing_cycle == BillingCycle.monthly:
        return _add_months(start_date, 1)
    if billing_cycle == BillingCycle.quarterly:
        return _add_months(start_date, 3)
    if billing_cycle == BillingCycle.yearly:
        return _add_months(start_date, 12)
    if billing_cycle == BillingCycle.custom:
        if billing_cycle_days is None or billing_cycle_days < 1:
            raise ValueError("Custom billing cycle requires billing_cycle_days")
        return start_date + timedelta(days=billing_cycle_days)
    raise ValueError(f"Unsupported billing cycle: {billing_cycle}")


def _add_months(start_date: date, months: int) -> date:
    month_index = start_date.month - 1 + months
    year = start_date.year + month_index // 12
    month = month_index % 12 + 1
    day = min(start_date.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)
