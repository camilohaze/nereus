# syntax=docker/dockerfile:1.6
FROM python:3.11-slim AS base
ENV DEBIAN_FRONTEND=noninteractive PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y curl --no-install-recommends build-essential libpq-dev  && rm -rf /var/lib/apt/lists/*
WORKDIR /app

FROM base AS dev
COPY services/forecast/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
COPY services/forecast /app
ENV PORT=8080
CMD ["uvicorn","main:app","--host","0.0.0.0","--port","8080"]

FROM base AS runtime
COPY services/forecast/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
COPY services/forecast /app
ENV PORT=8080
CMD ["uvicorn","main:app","--host","0.0.0.0","--port","8080"]
