FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY ./ /app
RUN python -m venv /venv && /venv/bin/pip install --no-cache-dir -r libs/requirements.txt
RUN useradd -m -u 10001 app && chown -R app:app /app /venv
USER 10001
ENTRYPOINT ["/venv/bin/python","-m","tools.nereus"]
