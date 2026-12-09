FROM python:3.11-slim

# Copy static uv binary instead of installing via pip
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
WORKDIR /app

# Disable .pyc/buffering; put prebuilt .venv on PATH so runtime doesn't invoke uv sync
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

# Copy lockfiles first so app code edits reuse the cached dependency layer
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY app ./app/
COPY scripts ./scripts/
COPY sql ./sql/

# Run as non-root user; bind 0.0.0.0 so host port mapping works; exec keeps PID 1 for SIGTERM
RUN useradd --create-home appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["sh", "-c", "python scripts/init_db.py && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
