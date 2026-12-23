"""PB-04: start data is loaded only by an explicit command."""

from datetime import time

from sqlalchemy import Engine, select, text
from sqlalchemy.orm import Session

from app.infrastructure.seed import seed
from app.infrastructure.tables import AvailabilityRule, Service


def test_migrations_do_not_load_data(engine: Engine) -> None:
    with engine.connect() as connection:
        assert connection.scalar(text("SELECT count(*) FROM service")) == 0
        assert connection.scalar(text("SELECT count(*) FROM availability_rule")) == 0


def test_seed_matches_the_persona(session: Session) -> None:
    assert seed(session) == {"service": 6, "availability_rule": 5}
    braids = session.scalars(select(Service).where(Service.name.like("Knotless%"))).one()
    assert (braids.duration_minutes, braids.price_cents, braids.is_active) == (240, 16000, True)
    rules = session.scalars(select(AvailabilityRule).order_by(AvailabilityRule.weekday)).all()
    assert [rule.weekday for rule in rules] == [2, 3, 4, 5, 6]  # Tuesday to Saturday
    assert {(rule.opens_at, rule.closes_at) for rule in rules} == {(time(10), time(18))}


def test_seed_does_not_overwrite_changes(session: Session) -> None:
    seed(session)
    service = session.scalars(select(Service).limit(1)).one()
    service.price_cents = 9900
    assert seed(session) == {"service": 0, "availability_rule": 0}
    session.refresh(service)
    assert service.price_cents == 9900
