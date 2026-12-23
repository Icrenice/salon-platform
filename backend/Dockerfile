# API image (PB-03). The same image later runs the maintenance job (PB-12)
# with a different command (technical design §3 C2).
FROM python:3.14.8-slim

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
COPY app ./app
USER app

EXPOSE 8000
CMD ["uvicorn", "app.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
