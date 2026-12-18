"""Interfaces the application layer needs from the outside world.

Infrastructure provides the implementations; tests can provide their own.
"""

from datetime import datetime
from typing import Protocol


class Clock(Protocol):
    """Source of the current time (design goal OD3).

    Implementations return a timezone-aware datetime in UTC, so time-bound
    rules (24 hours ahead, 15-minute hold, 48-hour cancellation) can be
    tested at any moment without touching the system clock.
    """

    def now(self) -> datetime: ...
