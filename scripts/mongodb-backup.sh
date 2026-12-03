#!/usr/bin/env bash
set -Eeuo pipefail

root_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root_dir"

compose_env="${COMPOSE_ENV_FILE:-deploy/.env}"
backup_dir="${BACKUP_DIR:-backups/mongodb}"
if [[ ! -f "$compose_env" ]]; then
  printf 'Compose env file not found: %s\n' "$compose_env" >&2
  exit 2
fi

umask 077
if [[ -d "$backup_dir" ]]; then
  :
elif [[ -e "$backup_dir" ]]; then
  printf 'Backup destination is not a directory: %s\n' "$backup_dir" >&2
  exit 2
else
  mkdir -p -- "$backup_dir"
  chmod 700 -- "$backup_dir"
fi
directory_mode="$(stat -c '%a' "$backup_dir")"
if [[ "$directory_mode" != '700' ]]; then
  printf 'Backup directory must have mode 700 (current mode: %s): %s\n' "$directory_mode" "$backup_dir" >&2
  exit 2
fi
temporary_file="$(mktemp "$backup_dir/.f096-backup.XXXXXX")"
backup_file="$backup_dir/f096-mongodb-$(date -u +%Y%m%dT%H%M%SZ)-$$.archive.gz"
cleanup() {
  if [[ -n "${temporary_file:-}" && -e "$temporary_file" ]]; then
    rm -f -- "$temporary_file"
  fi
}
trap cleanup EXIT

docker compose --env-file "$compose_env" -f compose.yaml exec -T mongo sh -ec '
  exec mongodump \
    --host 127.0.0.1 \
    --port 27017 \
    --username "$MONGO_INITDB_ROOT_USERNAME" \
    --password "$MONGO_INITDB_ROOT_PASSWORD" \
    --authenticationDatabase admin \
    --db "$MONGO_DATABASE" \
    --archive \
    --gzip \
    --quiet
' > "$temporary_file"

if [[ ! -s "$temporary_file" ]]; then
  printf 'mongodump returned an empty archive; no backup was retained\n' >&2
  exit 1
fi

chmod 600 -- "$temporary_file"
if [[ -e "$backup_file" ]]; then
  printf 'Refusing to overwrite existing backup: %s\n' "$backup_file" >&2
  exit 3
fi
mv -- "$temporary_file" "$backup_file"
temporary_file=''
printf 'Backup created: %s\n' "$backup_file"
