"""FastAPI application entry point.

Started as a factory, so configuration is read when the server starts and
not when the module is imported:

    uvicorn app.main:create_app --factory

Routes are added per backlog item; health checks follow in PB-19.
"""

from fastapi import FastAPI

from app.infrastructure.settings import Settings


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    app = FastAPI(title="Studio Noa API", version="0.1.0")
    app.state.settings = settings
    return app
