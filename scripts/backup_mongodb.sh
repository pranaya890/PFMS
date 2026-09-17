#!/bin/sh
#
# Back up the MongoDB database into backups/mongodb/ using mongodump.
#
# Usage:
#   ./scripts/backup_mongodb.sh
#
set -e

STAMP=$(date +%Y%m%d_%H%M%S)
OUT_DIR="$(dirname "$0")/../backups/mongodb"
mkdir -p "$OUT_DIR"
OUT_FILE="$OUT_DIR/pfms_mongodb_${STAMP}"

echo "[backup] Backing up MongoDB -> $OUT_FILE"
docker compose run --rm mongodb mongodump --gzip --archive \
  --uri "mongodb://mongodb:27017" --db pfms > "$OUT_FILE"

echo "[backup] Done: $OUT_FILE"
ls -lh "$OUT_FILE"