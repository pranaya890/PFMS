#!/bin/sh
#
# Back up the PostgreSQL database into backups/postgres/.
#
# Usage:
#   ./scripts/backup_postgres.sh            # store under backups/postgres/
#
# Restore with:
#   docker compose exec -T postgres psql -U "$POSTGRES_USER" "$POSTGRES_DB" < backups/postgres/pfms_YYYYmmdd_HHMMSS.dump
#
set -e

STAMP=$(date +%Y%m%d_%H%M%S)
OUT_DIR="$(dirname "$0")/../backups/postgres"
mkdir -p "$OUT_DIR"
OUT_FILE="$OUT_DIR/pfms_${STAMP}.dump"

echo "[backup] Backing up PostgreSQL -> $OUT_FILE"
docker compose exec -T postgres pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -F c -f "/tmp/backup.dump"
docker compose cp "postgres:/tmp/backup.dump" "$OUT_FILE"

echo "[backup] Done: $OUT_FILE"
ls -lh "$OUT_FILE"