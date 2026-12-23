"""The FastAPI application can be created with explicit or environment settings."""

import pytest
from fastapi import FastAPI

from app.infrastructure.settings import Settings
from app.main import create_app

URL = "postgresql://noa:example-password@db:5432/studio_noa"


def test_create_app_returns_fastapi_application() -> None:
    app = create_app(Settings(database_url=URL))
    assert isinstance(app, FastAPI)
    assert app.title == "Studio Noa API"
    assert app.state.settings.database_url == URL


def test_create_app_reads_environment_when_no_settings_given(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", URL)
    monkeypatch.setenv("APP_ENV", "test")
    assert create_app().state.settings.environment == "test"


def test_create_app_fails_fast_without_database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(ValueError, match="DATABASE_URL"):
        create_app()
