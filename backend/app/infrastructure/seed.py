"""Start data from the persona briefing (services and opening hours).

Runs only when someone asks for it:

    python -m app.infrastructure.seed

A table that already has rows is left alone, so running it again never
overwrites a price or opening time that was changed later.
"""

from datetime import time

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.infrastructure.database import build_engine
from app.infrastructure.settings import Settings
from app.infrastructure.tables import AvailabilityRule, Service

# Name, minutes, cents (persona briefing, services table).
SERVICES = [
    ("Wash & style", 45, 4500),
    ("Knotless braids (medium)", 240, 16000),
    ("Sew-in weave", 180, 14000),
    ("Wig install", 90, 8500),
    ("Evening make-up", 60, 6000),
    ("Bridal make-up", 90, 15000),
]

OPEN_DAYS = range(2, 7)  # BR1: Tuesday (2) to Saturday (6)


def seed(session: Session) -> dict[str, int]:
    """Fill empty tables; returns how many rows were added per table."""
    added = {"service": 0, "availability_rule": 0}
    if not session.scalar(select(func.count()).select_from(Service)):
        session.add_all(
            Service(name=name, duration_minutes=minutes, price_cents=cents)
            for name, minutes, cents in SERVICES
        )
        added["service"] = len(SERVICES)
    if not session.scalar(select(func.count()).select_from(AvailabilityRule)):
        session.add_all(
            AvailabilityRule(weekday=day, opens_at=time(10), closes_at=time(18))
            for day in OPEN_DAYS
        )
        added["availability_rule"] = len(OPEN_DAYS)
    session.flush()
    return added


def main() -> None:
    engine = build_engine(Settings.from_env().database_url)
    with Session(engine) as session, session.begin():
        added = seed(session)
    engine.dispose()
    for table, count in added.items():
        print(f"{table}: {count} rows added" if count else f"{table}: already filled, skipped")


if __name__ == "__main__":
    main()
