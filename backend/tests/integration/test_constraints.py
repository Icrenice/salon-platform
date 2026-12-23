"""IT-02: the database itself refuses invalid rows (OD1, BR12)."""

from collections.abc import Callable
from datetime import datetime, time, timedelta
from itertools import count
from typing import Any
from zoneinfo import ZoneInfo

import pytest
from psycopg.errors import CheckViolation, ExclusionViolation, UniqueViolation
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.domain.policy import DEFAULT_POLICY
from app.domain.status import ACTIVE_STATUSES, AppointmentStatus
from app.infrastructure.tables import (
    Appointment,
    AvailabilityRule,
    Base,
    Closure,
    Customer,
    Payment,
    PaymentEvent,
    Service,
)

TEN = datetime(2027, 1, 19, 10, 0, tzinfo=ZoneInfo("Europe/Amsterdam"))  # a Tuesday
number = count(1)

Book = Callable[..., Appointment]


@pytest.fixture
def book(session: Session) -> Book:
    """Stores an appointment; the start is in minutes after 10:00."""
    customer = Customer(name="Test Customer", email="test@example.com", phone="0600000000")
    session.add(customer)
    session.flush()

    def _book(start: int = 0, minutes: int = 60, **changes: Any) -> Appointment:
        n = next(number)
        starts_at = TEN + timedelta(minutes=start)
        ends_at = starts_at + timedelta(minutes=minutes)
        values: dict[str, Any] = {
            "public_token": f"token-{n}",
            "display_code": f"SN-{n}",
            "customer_id": customer.id,
            "status": AppointmentStatus.CONFIRMED,
            "starts_at": starts_at,
            "ends_at": ends_at,
            "blocked_until": ends_at + DEFAULT_POLICY.buffer,
            "held_until": starts_at,
            "total_price_cents": 6000,
            "deposit_cents": 2500,
            "idempotency_key": f"key-{n}",
        }
        appointment = Appointment(**values | changes)
        session.add(appointment)
        session.flush()
        return appointment

    return _book


def refused(error: IntegrityError, kind: type[Exception], constraint: str) -> bool:
    """True if PostgreSQL refused the row because of exactly this constraint."""
    diag = getattr(error.orig, "diag", None)
    return isinstance(error.orig, kind) and getattr(diag, "constraint_name", "") == constraint


@pytest.mark.parametrize("second", ACTIVE_STATUSES)
@pytest.mark.parametrize("first", ACTIVE_STATUSES)
@pytest.mark.parametrize(
    ("start", "minutes"),
    [
        pytest.param(0, 240, id="same slot"),
        pytest.param(60, 60, id="short one inside a long one"),
        pytest.param(-30, 60, id="overlaps the start"),
        pytest.param(210, 60, id="overlaps the end"),
        pytest.param(-60, 480, id="long one around it"),
        pytest.param(240, 60, id="starts in the buffer"),
    ],
)
def test_overlap_is_refused(book: Book, first: str, second: str, start: int, minutes: int) -> None:
    book(0, 240, status=first)
    with pytest.raises(IntegrityError) as error:
        book(start, minutes, status=second)
    assert refused(error.value, ExclusionViolation, "appointment_no_overlap")


@pytest.mark.parametrize("start", [255, -75], ids=["directly after", "directly before"])
def test_adjacent_appointment_is_accepted(book: Book, start: int) -> None:
    book(0, 240)
    assert book(start, 60).id  # 60 minutes plus 15 minutes buffer


@pytest.mark.parametrize("status", sorted(set(AppointmentStatus) - set(ACTIVE_STATUSES)))
def test_inactive_appointment_frees_the_slot(book: Book, status: str) -> None:
    book(status=status)
    assert book().id


def test_late_payment_cannot_take_an_occupied_slot(book: Book, session: Session) -> None:
    """V1, S15b: EXPIRED to CONFIRMED is refused when someone else has the slot."""
    late = book(status=AppointmentStatus.EXPIRED)
    book()
    late.status = AppointmentStatus.CONFIRMED
    with pytest.raises(IntegrityError) as error:
        session.flush()
    assert refused(error.value, ExclusionViolation, "appointment_no_overlap")


@pytest.mark.parametrize(
    ("changes", "constraint"),
    [
        ({"status": "PAID"}, "status_known"),
        ({"ends_at": TEN}, "ends_after_start"),
        ({"blocked_until": TEN + timedelta(minutes=59)}, "blocked_after_end"),
        ({"status": "HELD", "held_until": None}, "hold_has_end"),
        ({"deposit_cents": 6001}, "deposit_within_total"),
        ({"deposit_cents": -1}, "deposit_within_total"),
        ({"reschedule_count": -1}, "reschedule_count_not_negative"),
    ],
)
def test_invalid_appointment_is_refused(
    book: Book, changes: dict[str, Any], constraint: str
) -> None:
    with pytest.raises(IntegrityError) as error:
        book(**changes)
    assert refused(error.value, CheckViolation, f"ck_appointment_{constraint}")


@pytest.mark.parametrize("column", ["public_token", "display_code", "idempotency_key"])
def test_duplicate_appointment_key_is_refused(book: Book, column: str) -> None:
    book(0, **{column: "same"})
    with pytest.raises(IntegrityError) as error:
        book(120, **{column: "same"})
    assert refused(error.value, UniqueViolation, f"uq_appointment_{column}")


@pytest.mark.parametrize(
    ("row", "constraint"),
    [
        (Service(name="x", duration_minutes=0, price_cents=1), "ck_service_duration_positive"),
        (Service(name="x", duration_minutes=1, price_cents=-1), "ck_service_price_not_negative"),
        (Customer(name="x", email="  ", phone="1"), "ck_customer_email_not_empty"),
        (Closure(starts_at=TEN, ends_at=TEN), "ck_closure_ends_after_start"),
        (
            AvailabilityRule(weekday=0, opens_at=time(10), closes_at=time(18)),
            "ck_availability_rule_weekday_iso",
        ),
        (
            AvailabilityRule(weekday=2, opens_at=time(18), closes_at=time(10)),
            "ck_availability_rule_closes_after_open",
        ),
    ],
    ids=lambda value: value if isinstance(value, str) else "",
)
def test_invalid_row_is_refused(session: Session, row: Base, constraint: str) -> None:
    session.add(row)
    with pytest.raises(IntegrityError) as error:
        session.flush()
    assert refused(error.value, CheckViolation, constraint)


def test_webhook_event_is_stored_once(session: Session) -> None:
    def event() -> PaymentEvent:
        return PaymentEvent(
            provider="fake", event_id="evt-1", type="paid", external_payment_id="p-1", payload={}
        )

    session.add(event())
    session.flush()
    session.add(event())
    with pytest.raises(IntegrityError) as error:
        session.flush()
    assert refused(error.value, UniqueViolation, "uq_payment_event_provider_event_id")


def test_payments_without_provider_id_can_coexist(book: Book, session: Session) -> None:
    """The provider id is empty until the provider answers; retries must still fit."""
    appointment = book()
    session.add_all(
        Payment(
            appointment_id=appointment.id,
            provider="fake",
            amount_cents=2500,
            status="PENDING",
            idempotency_key=f"pay-{n}",
        )
        for n in range(2)
    )
    session.flush()
