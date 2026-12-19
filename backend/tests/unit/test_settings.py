"""Environment configuration (PB-03, technical design §11)."""

import pytest

from app.infrastructure.settings import Settings

URL = "postgresql://noa:s3cret-value@db:5432/studio_noa"


def test_reads_values_from_environment() -> None:
    s = Settings.from_env({"DATABASE_URL": URL, "APP_ENV": "dev"})
    assert s.database_url == URL
    assert s.environment == "dev"


def test_environment_defaults_to_local() -> None:
    assert Settings.from_env({"DATABASE_URL": URL}).environment == "local"


@pytest.mark.parametrize("env", [{}, {"DATABASE_URL": "  "}])
def test_missing_database_url_fails_fast(env: dict[str, str]) -> None:
    with pytest.raises(ValueError, match="DATABASE_URL is not set"):
        Settings.from_env(env)


def test_non_postgres_url_is_rejected() -> None:
    with pytest.raises(ValueError, match="PostgreSQL"):
        Settings.from_env({"DATABASE_URL": "sqlite:///local.db"})


def test_unknown_environment_is_rejected() -> None:
    with pytest.raises(ValueError, match="APP_ENV"):
        Settings.from_env({"DATABASE_URL": URL, "APP_ENV": "production"})


def test_password_never_appears_in_repr() -> None:
    # A repr ends up in logs and tracebacks; the URL holds the password (§11).
    assert "s3cret-value" not in repr(Settings.from_env({"DATABASE_URL": URL}))
