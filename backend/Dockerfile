FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev curl \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml ./
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -e ".[dev]" || pip install --no-cache-dir \
        fastapi uvicorn[standard] sqlalchemy alembic "psycopg[binary]" pgvector \
        pydantic pydantic-settings python-dotenv openai langgraph langchain-core \
        celery redis cryptography structlog google-auth google-auth-oauthlib \
        google-api-python-client httpx pytest pytest-asyncio ruff mypy

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
