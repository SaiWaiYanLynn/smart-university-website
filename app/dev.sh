#!/usr/bin/env bash
# Starts the backend (port 8000) and the frontend (port 5173). Stop both with Ctrl+C.
set -e
cd "$(dirname "$0")"
(cd backend && uv run uvicorn thales.main:app --port 8000) &
BACK=$!
trap 'kill $BACK 2>/dev/null' EXIT
cd frontend && npm run dev -- --host 127.0.0.1
