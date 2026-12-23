"""IT-01: the migrations build the complete schema (technical design §5)."""

from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from sqlalchemy import Engine, inspect, text

from app.infrastructure.tables import Base

TABLES = {
    "service",
    "customer",
    "appointment",
    "appointment_item",
    "payment",
    "payment_event",
    "refund",
    "availability_rule",
    "closure",
}


def constraints(engine: Engine, kind: str) -> set[str]:
    """Constraint names in the database; c = check, u = unique, x = exclusion."""
    query = text(
        "SELECT conname FROM pg_constraint "
        "WHERE contype = :kind AND connamespace = 'public'::regnamespace"
    )
    with engine.connect() as connection:
        return set(connection.scalars(query, {"kind": kind}))


def test_all_tables_exist(engine: Engine) -> None:
    assert set(inspect(engine).get_table_names()) == TABLES | {"alembic_version"}


def test_overlap_constraint_exists(engine: Engine) -> None:
    assert constraints(engine, "x") == {"appointment_no_overlap"}


def test_unique_constraints_exist(engine: Engine) -> None:
    assert constraints(engine, "u") == {
        "uq_appointment_public_token",
        "uq_appointment_display_code",
        "uq_appointment_idempotency_key",
        "uq_payment_provider_external_id",
        "uq_payment_idempotency_key",
        "uq_payment_event_provider_event_id",
        "uq_refund_idempotency_key",
    }


def test_check_constraints_exist(engine: Engine) -> None:
    assert constraints(engine, "c") == {
        "ck_service_duration_positive",
        "ck_service_price_not_negative",
        "ck_customer_email_not_empty",
        "ck_appointment_status_known",
        "ck_appointment_ends_after_start",
        "ck_appointment_blocked_after_end",
        "ck_appointment_hold_has_end",
        "ck_appointment_deposit_within_total",
        "ck_appointment_reschedule_count_not_negative",
        "ck_appointment_item_duration_positive",
        "ck_appointment_item_price_not_negative",
        "ck_payment_status_known",
        "ck_payment_amount_positive",
        "ck_refund_amount_positive",
        "ck_availability_rule_weekday_iso",
        "ck_availability_rule_closes_after_open",
        "ck_closure_ends_after_start",
    }


def test_every_timestamp_has_a_timezone(engine: Engine) -> None:
    query = text(
        "SELECT table_name || '.' || column_name FROM information_schema.columns "
        "WHERE table_schema = 'public' AND data_type = 'timestamp without time zone'"
    )
    with engine.connect() as connection:
        assert list(connection.scalars(query)) == []


def test_migrations_match_the_table_classes(engine: Engine) -> None:
    """A changed class without a migration (or the other way round) fails here."""
    with engine.connect() as connection:
        context = MigrationContext.configure(connection, opts={"compare_server_default": True})
        assert compare_metadata(context, Base.metadata) == []


def test_migrations_can_be_undone_and_repeated(engine: Engine, alembic_config: Config) -> None:
    try:
        command.downgrade(alembic_config, "base")
        assert inspect(engine).get_table_names() == ["alembic_version"]
    finally:
        command.upgrade(alembic_config, "head")
    assert set(inspect(engine).get_table_names()) == TABLES | {"alembic_version"}
