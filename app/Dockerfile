# One image for the website and the API. Build it from the folder app/ :  docker build -t thales .
FROM node:22-alpine AS web
WORKDIR /web
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
WORKDIR /srv
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen --no-dev
COPY backend/thales ./thales
COPY --from=web /web/dist ./site
# The sample database and the uploaded photos live in /data. Mount a volume there to keep them after a restart.
ENV THALES_FRONTEND_DIR=/srv/site THALES_DB_PATH=/data/thales.db THALES_UPLOAD_DIR=/data/uploads
RUN mkdir -p /data
EXPOSE 8000
CMD ["uv", "run", "--no-sync", "uvicorn", "thales.main:app", "--host", "0.0.0.0", "--port", "8000"]
