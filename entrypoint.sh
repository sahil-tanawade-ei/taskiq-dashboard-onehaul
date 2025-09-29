#!/bin/bash
set -euo pipefail

# Load environment variables
ENV_FILE=".env.${ENVIRONMENT}"
if [ -f "$ENV_FILE" ]; then
    echo "📂 Loading environment variables from $ENV_FILE..."
    set -a
    source <(grep -v '^\s*#' "$ENV_FILE" | sed 's/[[:space:]]*#.*//')
    set +a
else
    echo "❌ Environment file $ENV_FILE not found!"
    exit 1
fi

# Run database migrations only if FastAPI service
if [ "$1" = "backend" ]; then
    echo "📂 Running database migrations..."
    alembic -c app/alembic/primary.ini upgrade head
fi

exec "$@"
