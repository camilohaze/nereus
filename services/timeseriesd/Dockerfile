# syntax=docker/dockerfile:1.6
ARG PYTHON_IMAGE=python:3.11-slim
FROM $PYTHON_IMAGE AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

FROM base AS builder
RUN apt-get update && apt-get install -y --no-install-recommends curl g++ gcc git libpq-dev make && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt requirements.txt 2>/dev/null || true
COPY pyproject.toml poetry.lock* /app/ 2>/dev/null || true
RUN python -m venv /venv && . /venv/bin/activate && pip install --upgrade pip wheel && \    if [ -f requirements.txt ]; then pip install -r requirements.txt; elif [ -f pyproject.toml ]; then pip install .; fi
COPY . /app
RUN . /venv/bin/activate && if [ -f setup.py ] || [ -f pyproject.toml ]; then pip install -e . || true; fi

FROM base AS dev
COPY --from=builder /venv /venv
WORKDIR /app
COPY . /app
RUN useradd -m -u 10001 app && chown -R app:app /app /venv
USER 10001
ENV PATH="/venv/bin:$PATH"

FROM base AS runtime
RUN apt-get update && apt-get install -y --no-install-recommends curl g++ gcc git libpq-dev make && rm -rf /var/lib/apt/lists/*
COPY --from=builder /venv /venv
WORKDIR /app
COPY . /app
RUN useradd -m -u 10001 app && chown -R app:app /app /venv
USER 10001
ENV PATH="/venv/bin:$PATH"

# ensure psycopg2-binary for PostgreSQL/Timescale
RUN pip install --no-cache-dir psycopg2-binary
