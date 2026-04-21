#!/bin/bash
set -e

echo "Waiting for PostgreSQL..."
while ! pg_isready -h db -U "$POSTGRES_USER" -d "$POSTGRES_DB" -q; do
  sleep 1
done
echo "PostgreSQL is ready."

echo "Running migrations..."
uv run flask db upgrade || echo "No migrations to run yet (expected on first boot)."

echo "Starting application..."
exec "$@"
