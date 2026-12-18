"""The FastAPI application can be created (skeleton check for PB-02)."""

from fastapi import FastAPI

from app.main import create_app


def test_create_app_returns_fastapi_application() -> None:
    app = create_app()
    assert isinstance(app, FastAPI)
    assert app.title == "Studio Noa API"
