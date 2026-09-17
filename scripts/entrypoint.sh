#!/bin/sh
# Production entrypoint: wait for dependencies, migrate, then run the
# command passed in (gunicorn for django, celery worker for celery).
set -e

echo "[entrypoint] Waiting for PostgreSQL..."
python3 - <<'PYEOF'
import os, socket, time
host = os.environ.get("POSTGRES_HOST", "postgres")
port = int(os.environ.get("POSTGRES_PORT", "5432"))
for _ in range(60):
    try:
        s = socket.create_connection((host, port), timeout=2)
        s.close()
        break
    except OSError:
        time.sleep(1)
else:
    raise SystemExit(f"PostgreSQL at {host}:{port} did not become ready")
print("[entrypoint] PostgreSQL is ready.")
PYEOF

echo "[entrypoint] Running database migrations..."
python3 manage.py migrate --noinput

echo "[entrypoint] Collecting static files..."
python3 manage.py collectstatic --noinput

echo "[entrypoint] Executing: $*"
exec "$@"