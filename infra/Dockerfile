FROM python:3.12-slim
WORKDIR /app
COPY --from=ghcr.io/astral-sh/uv:0.12.10 /uv /usr/local/bin/uv
COPY . /app
RUN uv sync --locked --extra product --no-dev
RUN useradd --uid 10001 --create-home scammind && mkdir -p /app/local && chown scammind /app/local
ENV PYTHONPATH=/app
USER scammind
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=12s --start-period=20s CMD [".venv/bin/python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health/ready', timeout=10)"]
CMD [".venv/bin/uvicorn", "apps.api.main:app", "--host", "0.0.0.0", "--port", "8080", "--no-access-log"]
