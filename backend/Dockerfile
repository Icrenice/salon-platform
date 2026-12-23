# API image (PB-03). The same image also runs the migrations (PB-04) and later
# the maintenance job (PB-12), each with a different command (technical design §3 C2).
FROM python:3.14.8-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /srv

# Dependencies first, so this layer is reused when only the code changes.
# --require-hashes: every package must match the hash in the lock file.
COPY requirements.lock .
RUN pip install --require-hashes -r requirements.lock

# Never run the application as root.
RUN useradd --create-home --uid 10001 app

# Only for the integration tests (service "tests" in docker-compose.yml): adds
# the development tools. Compose mounts the source code over /srv.
FROM base AS test
COPY pyproject.toml .
COPY app ./app
RUN pip install -e ".[dev]"
USER app
CMD ["python", "-m", "pytest", "tests/integration", "-p", "no:cacheprovider"]

# The real image. It is the last stage, so it is the default.
FROM base AS runtime
COPY alembic.ini .
COPY migrations ./migrations
COPY app ./app
USER app

EXPOSE 8000
CMD ["uvicorn", "app.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
