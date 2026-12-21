# Build the approved React frontend without changing its source.
FROM node:22-bookworm-slim AS frontend
WORKDIR /build
COPY web/package.json web/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY web/ ./
RUN npm run build

FROM python:3.12-alpine AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    IPC_MAX_ACTIVE=8 IPC_MAX_SESSIONS=32 IPC_TASK_BUDGET=96 IPC_API_THREADS=12
WORKDIR /app
COPY requirements-web.txt ./
RUN pip install --no-cache-dir --upgrade pip==26.3.1 && pip install --no-cache-dir --only-binary=:all: -r requirements-web.txt \
    && addgroup -S -g 10001 ipc && adduser -S -D -H -u 10001 -G ipc -s /sbin/nologin ipc
RUN python -m pip check && python -m pip uninstall -y pip
COPY *.py ./
COPY --from=frontend /build/dist ./web/dist
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=15s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=2).read()"]
# One process is essential because browser sessions and admission slots are in memory.
CMD ["python", "-m", "uvicorn", "web_api:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1", "--no-proxy-headers", "--limit-concurrency", "64", "--timeout-keep-alive", "5", "--timeout-graceful-shutdown", "40"]




