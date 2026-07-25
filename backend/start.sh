#!/usr/bin/env bash
set -euo pipefail

# Run from the backend directory even when Render starts this script from repo root.
cd "$(dirname "$0")"

python - <<'PY'
from urllib.parse import urlparse
from app.core.config import DATABASE_URL

parsed = urlparse(DATABASE_URL)
print(
    "Database config:",
    f"user={parsed.username or '<missing>'}",
    f"host={parsed.hostname or '<missing>'}",
    f"port={parsed.port or '<missing>'}",
)
PY

alembic upgrade head
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-10000}"
