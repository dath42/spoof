# Образ для локальной разработки (аналог target develop в t12: зависимости + код src).
FROM python:3.13-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_COMPILE_BYTECODE=0 \
    VIRTUAL_ENV=/app/.venv \
    PATH="/app/.venv/bin:${PATH}"

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

COPY pyproject.toml uv.lock alembic.ini ./
RUN uv sync --frozen

COPY src ./src

RUN groupadd -r local_group && useradd -r -m -g local_group -u 11111 local_user
RUN chown -R local_user:local_group .
USER 11111

EXPOSE 8000
