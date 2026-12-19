"""Booking policy: every number from the persona in one place (technical design §6).

Each field names the business rule it comes from, so no "magic number" is
spread through the code. Working hours (BR1) are data in the
``availability_rule`` table, not a constant here.
"""

from dataclasses import dataclass
from datetime import timedelta
from zoneinfo import ZoneInfo


@dataclass(frozen=True, slots=True)
class BookingPolicy:
    buffer: timedelta = timedelta(minutes=15)  # BR2: buffer after every appointment
    min_lead_time: timedelta = timedelta(hours=24)  # BR3: book at least 24 hours ahead
    max_horizon: timedelta = timedelta(weeks=8)  # BR3: book at most 8 weeks ahead
    slot_step: timedelta = timedelta(minutes=30)  # BR4: start times on :00 and :30
    deposit_cents: int = 2000  # BR5: EUR 25 deposit, deducted from the total
    hold: timedelta = timedelta(minutes=15)  # BR7: slot held while paying
    free_cancel_before: timedelta = timedelta(hours=48)  # BR9, BR10: free cancel / reschedule
    timezone: str = "Europe/Amsterdam"  # U4: display and calculate in local time

    def __post_init__(self) -> None:
        durations = {
            "buffer": self.buffer,
            "min_lead_time": self.min_lead_time,
            "max_horizon": self.max_horizon,
            "slot_step": self.slot_step,
            "hold": self.hold,
            "free_cancel_before": self.free_cancel_before,
        }
        for name, value in durations.items():
            if value < timedelta(0):
                raise ValueError(f"{name} must not be negative")
        if self.slot_step == timedelta(0):
            raise ValueError("slot_step must be positive")
        if self.max_horizon <= self.min_lead_time:
            raise ValueError("max_horizon must be longer than min_lead_time")
        if self.deposit_cents <= 0:
            raise ValueError("deposit_cents must be positive")
        ZoneInfo(self.timezone)  # fails early on an unknown timezone

    @property
    def zone(self) -> ZoneInfo:
        return ZoneInfo(self.timezone)


DEFAULT_POLICY = BookingPolicy()
