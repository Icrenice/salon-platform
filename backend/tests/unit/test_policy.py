"""The booking policy matches the persona's business rules (technical design §6)."""

import dataclasses
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from app.domain.policy import DEFAULT_POLICY, BookingPolicy


def test_default_values_match_business_rules() -> None:
    p = DEFAULT_POLICY
    assert p.buffer == timedelta(minutes=15)  # BR2
    assert p.min_lead_time == timedelta(hours=24)  # BR3
    assert p.max_horizon == timedelta(weeks=8)  # BR3
    assert p.slot_step == timedelta(minutes=30)  # BR4
    assert p.deposit_cents == 2500  # BR5
    assert p.hold == timedelta(minutes=15)  # BR7
    assert p.free_cancel_before == timedelta(hours=48)  # BR9, BR10
    assert p.timezone == "Europe/Amsterdam"  # U4


def test_deposit_is_whole_cents() -> None:
    assert isinstance(DEFAULT_POLICY.deposit_cents, int)  # U3: never floats


def test_policy_cannot_be_changed_at_runtime() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        DEFAULT_POLICY.deposit_cents = 0  # type: ignore[misc]


def test_timezone_knows_dutch_summer_time() -> None:
    # Also proves the tz database is available (Windows has none built in).
    zone = DEFAULT_POLICY.zone
    winter = datetime(2027, 3, 23, 10, 0, tzinfo=zone)
    summer = datetime(2027, 3, 30, 10, 0, tzinfo=zone)
    assert winter.astimezone(UTC).hour == 9
    assert summer.astimezone(UTC).hour == 8
    assert zone == ZoneInfo("Europe/Amsterdam")


@pytest.mark.parametrize(
    "changes",
    [
        {"buffer": timedelta(minutes=-1)},
        {"slot_step": timedelta(0)},
        {"max_horizon": timedelta(hours=1)},
        {"deposit_cents": 0},
        {"timezone": "Not/AZone"},
    ],
)
def test_invalid_policy_is_rejected(changes: dict) -> None:
    with pytest.raises(Exception):
        BookingPolicy(**changes)
