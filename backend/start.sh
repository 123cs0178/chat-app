#!/usr/bin/env bash
set -euo pipefail

# Run from the backend directory even when Render starts this script from repo root.
cd "$(dirname "$0")"

alembic upgrade head
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-10000}"
