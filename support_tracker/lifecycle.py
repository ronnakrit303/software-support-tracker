from dataclasses import dataclass
from datetime import date, timedelta
from zoneinfo import ZoneInfo

from support_tracker.catalog import SupportWindow

BANGKOK = ZoneInfo("Asia/Bangkok")
WARNING_DAYS = 90
STALE_AFTER = timedelta(hours=48)
STATUS_PRIORITY = {
    status: priority
    for priority, status in enumerate(("expired", "near_eol", "unknown", "supported"))
}


@dataclass(frozen=True)
class Assessment:
    status: str
    ends_on: str | None = None
    days_to_cutoff: int | None = None


def assess(window: SupportWindow | None, as_of: date) -> Assessment:
    if window is None:
        return Assessment("unknown")

    if window.precision == "month":
        days_until_month = (date.fromisoformat(window.ends_on + "-01") - as_of).days
        if as_of.isoformat()[:7] == window.ends_on:
            status = "unknown"
        elif days_until_month < 0:
            status = "expired"
        elif days_until_month <= WARNING_DAYS:
            status = "near_eol"
        else:
            status = "supported"
        return Assessment(status, window.ends_on)

    remaining = (date.fromisoformat(window.ends_on) - as_of).days
    if remaining < 0:
        status = "expired"
    elif remaining <= WARNING_DAYS:
        status = "near_eol"
    else:
        status = "supported"
    return Assessment(status, window.ends_on, remaining)
