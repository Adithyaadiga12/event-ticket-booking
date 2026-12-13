"""One place for "now" and timezone handling."""
from datetime import datetime, timezone


def as_utc_naive(value: datetime) -> datetime:
    """Convert to naive UTC. Values without an offset are assumed to be UTC."""
    if value.tzinfo is None:
        return value
    try:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    except OverflowError:
        raise ValueError("Date is out of range")


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def has_started(start: datetime) -> bool:
    return start <= utc_now()
