"""Clock implementations (design goal OD3)."""

from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from app.application.ports import Clock
from app.infrastructure.clock import FixedClock, SystemClock

AMSTERDAM = ZoneInfo("Europe/Amsterdam")
# Reference moment of the test plan: Tuesday 12-01-2027 09:00 Europe/Amsterdam.
REFERENCE = datetime(2027, 1, 12, 9, 0, tzinfo=AMSTERDAM)


def use_clock(clock: Clock) -> datetime:
    """Stands in for application code that only knows the Clock interface."""
    return clock.now()


def test_fixed_clock_can_be_injected_where_a_clock_is_expected() -> None:
    assert use_clock(FixedClock(REFERENCE)) == REFERENCE


def test_fixed_clock_returns_utc() -> None:
    now = FixedClock(REFERENCE).now()
    assert now.tzinfo == UTC
    assert now == datetime(2027, 1, 12, 8, 0, tzinfo=UTC)


def test_fixed_clock_stands_still_until_moved() -> None:
    clock = FixedClock(REFERENCE)
    assert clock.now() == clock.now()
    clock.advance(timedelta(hours=8, minutes=1))  # e.g. IT-14: session expired
    assert clock.now() == REFERENCE + timedelta(hours=8, minutes=1)
    clock.set(datetime(2027, 3, 30, 10, 0, tzinfo=AMSTERDAM))
    assert clock.now() == datetime(2027, 3, 30, 8, 0, tzinfo=UTC)


@pytest.mark.parametrize("make", [lambda m: FixedClock(m), lambda m: FixedClock(REFERENCE).set(m)])
def test_naive_datetime_is_rejected(make: Callable[[datetime], object]) -> None:
    with pytest.raises(ValueError):
        make(datetime(2027, 1, 12, 9, 0))


def test_system_clock_returns_current_utc_time() -> None:
    before = datetime.now(UTC)
    now = use_clock(SystemClock())
    after = datetime.now(UTC)
    assert now.tzinfo == UTC
    assert before <= now <= after
