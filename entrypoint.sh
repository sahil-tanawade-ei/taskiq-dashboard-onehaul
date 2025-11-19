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

# Run migrations (optional, only in API container)
# if [[ "${1:-}" == "api" ]]; then
#     echo "📜 Running Alembic migrations..."
#     alembic -c app/alembic/primary.ini upgrade head
# fi

case "${1:-}" in
  api)
    echo "🚀 Starting FastAPI on port 8005..."
    exec uvicorn app.main:app --host 0.0.0.0 --port 8005 --reload
    ;;
  worker)
    echo "⚙️ Starting Celery worker..."
    exec celery -A celery_worker worker --loglevel=info --concurrency=1
    ;;
  beat)
    echo "⏰ Starting Celery Beat..."
    # Optional: use django_celery_beat scheduler when requested
    if [ "${USE_DJANGO_BEAT:-0}" = "1" ]; then
      exec celery -A celery_worker beat --loglevel=info --scheduler django_celery_beat.schedulers:DatabaseScheduler
    else
      exec celery -A celery_worker beat --loglevel=info
    fi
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
