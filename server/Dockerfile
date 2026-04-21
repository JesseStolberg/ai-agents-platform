FROM python:3.14-slim AS base

RUN apt-get update && apt-get install -y --no-install-recommends \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Create appuser and the dirs uv will write to, while we're still root
RUN useradd -m -s /bin/bash appuser \
    && mkdir -p /app /opt/venv /home/appuser/.cache \
    && chown -R appuser:appuser /app /opt/venv /home/appuser

WORKDIR /app
USER appuser

ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_CACHE_DIR=/home/appuser/.cache/uv

# uv sync now runs as appuser -- downloaded Python lands in
# /home/appuser/.local/share/uv/python/... which appuser can traverse
COPY --chown=appuser:appuser pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

COPY --chown=appuser:appuser . .
RUN chmod +x entrypoint.sh

EXPOSE 5000

CMD ["uv", "run", "gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:create_app()"]