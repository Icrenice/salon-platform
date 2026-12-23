"""Clock implementations (design goal OD3)."""

from datetime import UTC, datetime, timedelta


class SystemClock:
    """The real current time, in UTC."""

    def now(self) -> datetime:
        return datetime.now(UTC)


class FixedClock:
    """A clock that stands still until it is moved; for tests and simulations."""

    def __init__(self, moment: datetime) -> None:
        self._moment = _to_utc(moment)

    def now(self) -> datetime:
        return self._moment

    def set(self, moment: datetime) -> None:
        self._moment = _to_utc(moment)

    def advance(self, delta: timedelta) -> None:
        self._moment = self._moment + delta


def _to_utc(moment: datetime) -> datetime:
    if moment.tzinfo is None or moment.utcoffset() is None:
        raise ValueError("moment must be timezone-aware")
    return moment.astimezone(UTC)
