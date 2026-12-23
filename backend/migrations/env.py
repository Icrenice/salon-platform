"""Alembic entry point: connects to the database and runs the migrations."""

from alembic import context

from app.infrastructure.database import build_engine
from app.infrastructure.settings import Settings
from app.infrastructure.tables import Base


def run_migrations() -> None:
    # Tests pass their own URL; every other run uses DATABASE_URL.
    url = context.config.attributes.get("database_url") or Settings.from_env().database_url
    engine = build_engine(url)
    try:
        with engine.connect() as connection:
            context.configure(connection=connection, target_metadata=Base.metadata)
            # One transaction: a failing migration leaves nothing half done.
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


if context.is_offline_mode():
    raise SystemExit("Offline mode (--sql) is not supported; connect to a database.")
run_migrations()
