#!/bin/bash
set -euo pipefail

# Load environment variables
ENV_FILE=".env.${ENVIRONMENT}"
if [ -f "$ENV_FILE" ]; then
    set -a
    # Strip comments and blank lines
    source <(grep -v '^\s*#' "$ENV_FILE" | sed 's/[[:space:]]*#.*//')
    set +a
fi

case "${1:-}" in
  api)
    echo "🚀 Starting FastAPI on port 8005..."
    exec uvicorn app.main:app --host 0.0.0.0 --port 8005 --reload
    ;;

worker)
  echo "⚙️ Starting Celery worker..."

  mkdir -p /app/logs
  chmod 777 /app/logs

  exec celery -A celery_worker worker \
    --loglevel=info \
    --concurrency=1 \
    --logfile=/app/logs/celery_worker.log
  ;;

  beat)
    echo "⏰ Starting Celery Beat..."
    exec celery -A celery_worker beat --loglevel=info
    ;;

  flower)
    echo "🌸 Starting Celery Flower on port 5555..."
    exec celery -A celery_worker flower \
      --port=5555 \
      --url_prefix=/celery \
      --basic_auth="${CELERY_FLOWER_USERNAME}:${CELERY_FLOWER_PASSWORD}"
    ;;

  *)
    echo "❌ Unknown service: ${1:-}"
    echo "Usage: entrypoint.sh [api|worker|beat|flower]"
    exit 1
    ;;
esac
