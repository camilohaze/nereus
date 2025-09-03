FROM python:3.11-slim
WORKDIR /workspace
COPY requirements-dev.txt /tmp/requirements-dev.txt
RUN pip install --no-cache-dir -r /tmp/requirements-dev.txt
ENTRYPOINT ["bash","-lc"]
CMD ["pre-commit run --all-files"]
