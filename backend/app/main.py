"""FastAPI application entry point.

Routes are added per backlog item; health checks follow in PB-19.
"""

from fastapi import FastAPI


def create_app() -> FastAPI:
    return FastAPI(title="Studio Noa API", version="0.1.0")


app = create_app()
