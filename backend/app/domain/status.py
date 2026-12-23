"""Status values (technical design §6).

Only the names live here; which transitions are allowed is added in PB-07.
"""

from enum import StrEnum


class AppointmentStatus(StrEnum):
    HELD = "HELD"
    CONFIRMED = "CONFIRMED"
    EXPIRED = "EXPIRED"
    CANCELLED_REFUNDED = "CANCELLED_REFUNDED"
    CANCELLED_FORFEITED = "CANCELLED_FORFEITED"
    CANCELLED_BY_ARTIST = "CANCELLED_BY_ARTIST"
    NO_SHOW = "NO_SHOW"
    COMPLETED = "COMPLETED"


# Only these occupy the calendar (BR12).
ACTIVE_STATUSES = (AppointmentStatus.HELD, AppointmentStatus.CONFIRMED)


class PaymentStatus(StrEnum):
    PENDING = "PENDING"
    PAID = "PAID"
    FAILED = "FAILED"
    EXPIRED = "EXPIRED"
    REFUNDED = "REFUNDED"
