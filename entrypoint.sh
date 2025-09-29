#!/bin/bash
set -euo pipefail

# Load environment variables
ENV_FILE=".env.${ENVIRONMENT}"
if [ -f "$ENV_FILE" ]; then
    set -a
    source <(grep -v '^\s*#' "$ENV_FILE" | sed 's/[[:space:]]*#.*//')
    set +a
fi

# Run migrations (optional)
# alembic -c app/alembic/primary.ini upgrade head

# Start FastAPI
exec uvicorn app.main:app --host 0.0.0.0 --port 8005

# Start Celery worker
exec celery -A celery_worker worker --loglevel=info

# Start Celery Flower
exec celery -A celery_worker flower \
    --port=5555 \
    --url_prefix=/celery \
    --basic_auth="${CELERY_FLOWER_USERNAME}:${CELERY_FLOWER_PASSWORD}"

echo "✅ Application started for $ENVIRONMENT."
exec "$@"
