# Образ для локальной разработки (аналог target develop в t12: зависимости + код src).
FROM python:3.13-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_COMPILE_BYTECODE=0

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen

COPY src ./src

EXPOSE 8000

CMD ["uv", "run", "uvicorn", "src.main:fastapi_app", "--host", "0.0.0.0", "--port", "8000", "--reload", "--reload-dir", "/app/src"]
