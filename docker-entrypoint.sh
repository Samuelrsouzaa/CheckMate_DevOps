#!/bin/sh
set -e

if [ "${RUN_MIGRATIONS:-true}" = "true" ]; then
  echo '{"level":"INFO","logger":"entrypoint","message":"Running database migrations with Alembic"}'
  alembic upgrade head
  echo '{"level":"INFO","logger":"entrypoint","message":"Database migrations completed"}'
fi

exec "$@"
