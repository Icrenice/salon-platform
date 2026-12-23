"""Database tables (technical design §5).

These classes describe the schema for the code. The database itself changes
only through the Alembic migrations in ``backend/migrations``; a test checks
that the two are the same.

Times are ``timestamptz`` (U4) and amounts are whole cents (U3).
"""

from collections.abc import Iterable
from datetime import datetime, time
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    MetaData,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, ExcludeConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.domain.status import ACTIVE_STATUSES, AppointmentStatus, PaymentStatus


def one_of(column: str, values: Iterable[str]) -> str:
    """SQL condition that allows only fixed values, e.g. ``status IN ('A', 'B')``."""
    return f"{column} IN ({', '.join(f"'{value}'" for value in values)})"


class Base(DeclarativeBase):
    # Predictable constraint names, so a migration can refer to them later.
    metadata = MetaData(
        naming_convention={
            "pk": "pk_%(table_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s",
            "uq": "uq_%(table_name)s_%(column_0_N_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
        }
    )
    type_annotation_map = {
        datetime: DateTime(timezone=True),
        dict[str, Any]: JSONB,
    }

    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), sort_order=100)
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now(), sort_order=101
    )


class Service(Base):
    __tablename__ = "service"
    __table_args__ = (
        CheckConstraint("duration_minutes > 0", name="duration_positive"),
        CheckConstraint("price_cents >= 0", name="price_not_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    description: Mapped[str] = mapped_column(server_default="")
    duration_minutes: Mapped[int]
    price_cents: Mapped[int]
    is_active: Mapped[bool] = mapped_column(server_default=text("true"))


class Customer(Base):
    __tablename__ = "customer"
    __table_args__ = (CheckConstraint("btrim(email) <> ''", name="email_not_empty"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    email: Mapped[str]
    phone: Mapped[str]


class Appointment(Base):
    __tablename__ = "appointment"
    __table_args__ = (
        # OD1, BR12: the database refuses two active appointments that overlap.
        # '[)' includes the start and excludes the end, so back-to-back is fine.
        ExcludeConstraint(
            (text("tstzrange(starts_at, blocked_until, '[)')"), "&&"),
            name="appointment_no_overlap",
            using="gist",
            where=text(one_of("status", ACTIVE_STATUSES)),
        ),
        CheckConstraint(one_of("status", AppointmentStatus), name="status_known"),
        CheckConstraint("ends_at > starts_at", name="ends_after_start"),
        CheckConstraint("blocked_until >= ends_at", name="blocked_after_end"),
        # Without an end time a hold would occupy its slot forever (BR7).
        CheckConstraint("status <> 'HELD' OR held_until IS NOT NULL", name="hold_has_end"),
        CheckConstraint(
            "deposit_cents >= 0 AND deposit_cents <= total_price_cents", name="deposit_within_total"
        ),
        CheckConstraint("reschedule_count >= 0", name="reschedule_count_not_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    public_token: Mapped[str] = mapped_column(unique=True)
    display_code: Mapped[str] = mapped_column(unique=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customer.id"))
    status: Mapped[str]
    starts_at: Mapped[datetime]
    ends_at: Mapped[datetime]
    blocked_until: Mapped[datetime]  # ends_at plus the buffer (BR2)
    held_until: Mapped[datetime | None]
    total_price_cents: Mapped[int]
    deposit_cents: Mapped[int]
    reschedule_count: Mapped[int] = mapped_column(server_default="0")
    note: Mapped[str | None]
    idempotency_key: Mapped[str] = mapped_column(unique=True)


class AppointmentItem(Base):
    """A booked service, with the name, price and duration at booking time."""

    __tablename__ = "appointment_item"
    __table_args__ = (
        CheckConstraint("duration_minutes > 0", name="duration_positive"),
        CheckConstraint("price_cents >= 0", name="price_not_negative"),
    )

    appointment_id: Mapped[int] = mapped_column(ForeignKey("appointment.id"), primary_key=True)
    position: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    service_id: Mapped[int] = mapped_column(ForeignKey("service.id"))
    name_snapshot: Mapped[str]
    duration_minutes: Mapped[int]
    price_cents: Mapped[int]


class Payment(Base):
    """One payment attempt."""

    __tablename__ = "payment"
    __table_args__ = (
        UniqueConstraint("provider", "external_id"),
        CheckConstraint(one_of("status", PaymentStatus), name="status_known"),
        CheckConstraint("amount_cents > 0", name="amount_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    appointment_id: Mapped[int] = mapped_column(ForeignKey("appointment.id"))
    provider: Mapped[str]
    external_id: Mapped[str | None]  # unknown until the provider has answered
    amount_cents: Mapped[int]
    status: Mapped[str]
    idempotency_key: Mapped[str] = mapped_column(unique=True)
    checkout_url: Mapped[str | None]


class PaymentEvent(Base):
    """Webhook inbox (technical design §8).

    No foreign key to payment: an event is always stored first, even when it
    is about a payment we do not know.
    """

    __tablename__ = "payment_event"
    __table_args__ = (UniqueConstraint("provider", "event_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    provider: Mapped[str]
    event_id: Mapped[str]
    type: Mapped[str]
    external_payment_id: Mapped[str]
    payload: Mapped[dict[str, Any]]
    received_at: Mapped[datetime] = mapped_column(server_default=func.now())
    processed_at: Mapped[datetime | None]


class Refund(Base):
    __tablename__ = "refund"
    __table_args__ = (CheckConstraint("amount_cents > 0", name="amount_positive"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    payment_id: Mapped[int] = mapped_column(ForeignKey("payment.id"))
    amount_cents: Mapped[int]
    status: Mapped[str]  # allowed values follow with the refund flow (PB-14)
    reason: Mapped[str]
    external_id: Mapped[str | None]
    idempotency_key: Mapped[str] = mapped_column(unique=True)


class AvailabilityRule(Base):
    """Opening hours per weekday (BR1), in local time. No row means closed."""

    __tablename__ = "availability_rule"
    __table_args__ = (
        CheckConstraint("weekday BETWEEN 1 AND 7", name="weekday_iso"),
        CheckConstraint("closes_at > opens_at", name="closes_after_open"),
    )

    # ISO weekday: Monday is 1, Sunday is 7.
    weekday: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    opens_at: Mapped[time]
    closes_at: Mapped[time]


class Closure(Base):
    """A period in which nothing can be booked (BR13)."""

    __tablename__ = "closure"
    __table_args__ = (CheckConstraint("ends_at > starts_at", name="ends_after_start"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    starts_at: Mapped[datetime]
    ends_at: Mapped[datetime]
    reason: Mapped[str | None]
