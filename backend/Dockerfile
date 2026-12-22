# EventHub API. Build context: backend/
FROM python:3.13-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.8 /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

FROM python:3.13-slim
RUN useradd --create-home --uid 1000 app
WORKDIR /app
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY --from=build /app/.venv /app/.venv
COPY alembic.ini ./
COPY migrations ./migrations
COPY documents ./documents
COPY app ./app
COPY docker-entrypoint.sh ./
RUN mkdir -p .models && chown -R app:app /app && chmod +x docker-entrypoint.sh
USER app
# Pinned, checksum-verified encoder for offline policy search.
RUN DATABASE_URL=postgresql+psycopg://x:x@localhost/x JWT_SECRET=build-only-placeholder-build-only-placeholder python -m app.rag setup
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=5s --start-period=60s --retries=5 \
  CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/health', timeout=3)"
ENTRYPOINT ["./docker-entrypoint.sh"]
