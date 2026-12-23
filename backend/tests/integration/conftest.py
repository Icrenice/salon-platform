"""Integration tests run against a real, separate PostgreSQL (test plan §7).

    docker compose run --rm --build tests

Docker Compose and CI set TEST_DATABASE_URL.
"""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, make_url, text
from sqlalchemy.orm import Session

from app.infrastructure.database import build_engine

BACKEND = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session")
def database_url() -> str:
    url = os.environ.get("TEST_DATABASE_URL", "")
    if not url:
        pytest.exit("TEST_DATABASE_URL is not set; see tests/integration/conftest.py", returncode=2)
    # These tests empty the database, so never touch one that is not for testing.
    if not (make_url(url).database or "").endswith("_test"):
        pytest.exit("The test database name must end with _test", returncode=2)
    return url


@pytest.fixture(scope="session")
def alembic_config(database_url: str) -> Config:
    config = Config(BACKEND / "alembic.ini")
    config.attributes["database_url"] = database_url
    return config


@pytest.fixture(scope="session")
def engine(database_url: str, alembic_config: Config) -> Iterator[Engine]:
    """An empty database, brought to the latest version by the real migrations."""
    engine = build_engine(database_url)
    with engine.begin() as connection:
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))
    command.upgrade(alembic_config, "head")
    yield engine
    engine.dispose()


@pytest.fixture
def session(engine: Engine) -> Iterator[Session]:
    """A session whose changes are rolled back, so every test starts clean."""
    with Session(engine) as session:
        yield session
        session.rollback()
