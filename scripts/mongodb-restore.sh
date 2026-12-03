#!/usr/bin/env bash
set -Eeuo pipefail

if [[ $# -ne 3 ]]; then
  printf 'Usage: %s <archive.gz> <source-database> <new-f096_restore-database>\n' "$0" >&2
  exit 2
fi

root_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root_dir"
compose_env="${COMPOSE_ENV_FILE:-deploy/.env}"
archive="$(realpath -- "$1")"
source_database="$2"
target_database="$3"

if [[ ! -f "$compose_env" || ! -f "$archive" || ! -s "$archive" ]]; then
  printf 'A Compose env file and non-empty backup archive are required\n' >&2
  exit 2
fi
if [[ ! "$source_database" =~ ^[A-Za-z0-9_-]+$ \
  || ! "$target_database" =~ ^f096_restore_[A-Za-z0-9_-]+$ \
  || "$source_database" == "$target_database" ]]; then
  printf 'Source must be a database name; restore target must start with f096_restore_\n' >&2
  exit 2
fi

target_exists="$(
  docker compose --env-file "$compose_env" -f compose.yaml exec -T \
    -e RESTORE_TARGET_DATABASE="$target_database" mongo sh -ec '
      exec mongosh --quiet \
        --username "$MONGO_INITDB_ROOT_USERNAME" \
        --password "$MONGO_INITDB_ROOT_PASSWORD" \
        --authenticationDatabase admin \
        --eval "db.getMongo().getDBNames().includes(process.env.RESTORE_TARGET_DATABASE)"
    '
)"
if [[ "$target_exists" == 'true' ]]; then
  printf 'Refusing to overwrite existing database: %s\n' "$target_database" >&2
  exit 3
fi

docker compose --env-file "$compose_env" -f compose.yaml exec -T \
  -e RESTORE_SOURCE_DATABASE="$source_database" \
  -e RESTORE_TARGET_DATABASE="$target_database" mongo sh -ec '
  exec mongorestore \
    --host 127.0.0.1 \
    --port 27017 \
    --username "$MONGO_INITDB_ROOT_USERNAME" \
    --password "$MONGO_INITDB_ROOT_PASSWORD" \
    --authenticationDatabase admin \
    --archive \
    --gzip \
    --nsFrom="$RESTORE_SOURCE_DATABASE.*" \
    --nsTo="$RESTORE_TARGET_DATABASE.*"
' < "$archive"

printf 'Restored into new database: %s\n' "$target_database"
printf 'The source database was not modified. Verify the restored collections before changing application configuration.\n'
