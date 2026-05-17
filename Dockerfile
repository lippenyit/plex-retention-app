# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Multi-stage Dockerfile for Plex Retention Manager.
# Production stage: builds the React frontend, then serves everything via
# the FastAPI backend (static files + API on a single port).
# Development stage: runs backend and frontend dev servers separately.

# ─── Frontend build ────────────────────────────────────────────────────────────
FROM node:20-alpine AS frontend-build

WORKDIR /build/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# ─── Backend production image ──────────────────────────────────────────────────
FROM python:3.12-slim AS production

# Non-root user for filesystem safety
RUN useradd -m -u 1000 appuser

WORKDIR /app

# System deps for aiosqlite and file operations
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Application code + dependencies
COPY backend/ ./backend/
RUN pip install --no-cache-dir --upgrade pip setuptools>=61 && \
    pip install --no-cache-dir ./backend/

# Frontend static files served by FastAPI
COPY --from=frontend-build /build/frontend/dist ./frontend/dist

# Persistent volume mount points
RUN mkdir -p /config /quarantine /media && \
    chown -R appuser:appuser /config /quarantine /media /app

USER appuser

EXPOSE 7878

HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:7878/health || exit 1

CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "7878"]

# ─── Development stage ─────────────────────────────────────────────────────────
FROM production AS development

USER root
RUN pip install --no-cache-dir watchfiles
USER appuser

CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "7878", "--reload"]
