#!/usr/bin/env bash
set -Eeuo pipefail

if [[ ! "$MONGO_DATABASE" =~ ^[A-Za-z0-9_-]+$ \
  || ! "$MONGO_APP_USERNAME" =~ ^[A-Za-z0-9_-]+$ \
  || ! "$MONGO_APP_PASSWORD" =~ ^[A-Fa-f0-9]{64,}$ ]]; then
  printf 'Mongo app database/user must be simple names and its password must be hex (64+ characters)\n' >&2
  exit 1
fi

mongosh "$MONGO_DATABASE" --quiet \
  --username "$MONGO_INITDB_ROOT_USERNAME" \
  --password "$MONGO_INITDB_ROOT_PASSWORD" \
  --authenticationDatabase admin \
  --eval "db.createUser({
    user: '$MONGO_APP_USERNAME',
    pwd: '$MONGO_APP_PASSWORD',
    roles: [{ role: 'readWrite', db: '$MONGO_DATABASE' }]
  })"
