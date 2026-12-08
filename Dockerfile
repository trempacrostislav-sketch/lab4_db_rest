# Образ RAG-агента (ЛР8)
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.5 /uv /bin/
ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    PYTHONPATH=/app/src \
    PYTHONUNBUFFERED=1 \
    PYTHONIOENCODING=utf-8 \
    PATH="/opt/venv/bin:$PATH"
WORKDIR /app
COPY pyproject.toml ./
RUN uv sync --no-install-project --no-dev --group agent
COPY . .
ENTRYPOINT ["python", "-m", "bike_agent"]
