FROM python:3.13-slim

RUN pip install --no-cache-dir uv

WORKDIR /app
COPY backend backend
COPY data/lancedb data/lancedb

WORKDIR /app/backend
RUN uv sync --no-dev

CMD ["uv", "run", "uvicorn", "backend.api:app", "--host", "0.0.0.0", "--port", "8000"]