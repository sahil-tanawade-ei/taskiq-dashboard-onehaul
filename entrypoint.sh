#!/bin/bash
set -euo pipefail

# Load environment variables
ENV_FILE=".env.${ENVIRONMENT}"
if [ -f "$ENV_FILE" ]; then
    set -a
    source <(grep -v '^\s*#' "$ENV_FILE" | sed 's/[[:space:]]*#.*//')
    set +a
fi

# Generate and install dev dependencies at runtime
if [ "$ENVIRONMENT" = "development" ]; then
    echo "📦 Generating and installing development dependencies..."
    pip-compile requirements-dev.in
    pip install -r requirements-dev.txt
else
    echo "📦 Generating and installing production dependencies..."
    pip-compile requirements.in
    pip install -r requirements.txt
fi

# Run migrations (optional)
alembic -c app/alembic/primary.ini upgrade head

# Start FastAPI
nohup uvicorn app.main:app --host 0.0.0.0 --port 8005 > logs/uvicorn.log 2>&1 &

# Start Celery worker
nohup celery -A celery_worker worker --loglevel=info > logs/celery.log 2>&1 &

# Start Celery Flower
nohup celery -A celery_worker flower \
    --port=5555 \
    --url_prefix=/celery \
    --basic_auth="${CELERY_FLOWER_USERNAME}:${CELERY_FLOWER_PASSWORD}" \
    > logs/flower.log 2>&1 &

echo "✅ Application started for $ENVIRONMENT."
exec "$@"
