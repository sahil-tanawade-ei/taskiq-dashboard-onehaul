#!/bin/bash
set -euo pipefail

# Ensure logs directory exists
mkdir -p logs

# Load environment variables
ENV_FILE=".env.${ENVIRONMENT}"
if [ -f "$ENV_FILE" ]; then
    set -a
    source <(grep -v '^\s*#' "$ENV_FILE" | sed 's/[[:space:]]*#.*//')
    set +a
fi

# Install dependencies at runtime
if [ "$ENVIRONMENT" = "development" ]; then
    echo "📦 Installing development dependencies..."
    pip install --upgrade pip pip-tools
    pip-compile requirements-dev.in
    pip install -r requirements-dev.txt
else
    echo "📦 Installing production dependencies..."
    pip install --upgrade pip pip-tools
    pip-compile requirements.in
    pip install -r requirements.txt
fi

# Run migrations
alembic -c app/alembic/primary.ini upgrade head

# Start all services in foreground
echo "🚀 Starting FastAPI..."
uvicorn app.main:app --host 0.0.0.0 --port 8005 &

echo "🚀 Starting Celery worker..."
celery -A celery_worker worker --loglevel=info &

echo "🚀 Starting Celery Flower..."
celery -A celery_worker flower \
    --port=5555 \
    --url_prefix=/celery \
    --basic_auth="${CELERY_FLOWER_USERNAME}:${CELERY_FLOWER_PASSWORD}" &

# Wait for all background processes to exit
wait
