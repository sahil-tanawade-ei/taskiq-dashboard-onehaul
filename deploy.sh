#!/bin/bash
set -euo pipefail

# ==========================
# 0. Detect environment (dev/prod)
# ==========================
if [ "${2:-}" = "production" ]; then
    ENVIRONMENT="production"
else
    ENVIRONMENT="development"
fi

ENV_FILE=".env.$ENVIRONMENT"

# ==========================
# Load environment
# ==========================
if [ -f "$ENV_FILE" ]; then
    echo "📂 Loading environment variables from $ENV_FILE..."
    set -a
    source <(grep -v '^\s*#' "$ENV_FILE" | sed 's/[[:space:]]*#.*//')
    set +a
else
    echo "❌ Environment file $ENV_FILE not found!"
    exit 1
fi

# ==========================
# 1. Git checkout
# ==========================
if [ -z "${1:-}" ]; then
    read -p "Enter the git branch to deploy: " BRANCH
else
    BRANCH="$1"
fi

echo "🌀 Checking out to branch: $BRANCH"
git fetch origin
git checkout "$BRANCH"
git pull origin "$BRANCH"

# ==========================
# 2. Virtualenv
# ==========================
echo "🐍 Activating virtual environment..."
source venv/bin/activate

# ==========================
# 3. Pip-tools
# ==========================
if ! pip show pip-tools >/dev/null 2>&1; then
    pip install pip-tools
fi

echo "📦 Syncing dependencies..."
pip-sync requirements.txt

# ==========================
# 4. Alembic migrations
# ==========================
echo "📂 Running database migrations..."
alembic -c app/alembic/primary.ini upgrade head

# ==========================
# 5. Logs directory
# ==========================
mkdir -p logs

# ==========================
# 6. Stop Old Uvicorn
# ==========================
echo "🛑 Stopping Uvicorn (port 8005)..."
UV_PID=$(lsof -ti:8005 || true)
if [ -n "$UV_PID" ]; then
    kill -9 $UV_PID
    echo "✅ Stopped Uvicorn (PID: $UV_PID)"
else
    echo "ℹ️ No Uvicorn running"
fi

# ==========================
# 7. Stop Old Celery Worker
# ==========================
echo "🛑 Stopping Celery workers..."
CELERY_PIDS=$(pgrep -f "celery.*worker" || true)

if [ -n "$CELERY_PIDS" ]; then
    echo "✅ Killing Celery worker PIDs: $CELERY_PIDS"
    kill -9 $CELERY_PIDS
else
    echo "ℹ️ No Celery worker running"
fi

# ==========================
# 8. Stop Old Flower
# ==========================
echo "🛑 Stopping Celery Flower..."
FLOWER_PIDS=$(pgrep -f "celery.*flower" || true)

if [ -n "$FLOWER_PIDS" ]; then
    echo "✅ Killing Flower PIDs: $FLOWER_PIDS"
    kill -9 $FLOWER_PIDS
else
    echo "ℹ️ No Flower running"
fi

# ==========================
# 9. Start FastAPI
# ==========================
echo "🚀 Starting FastAPI..."
nohup uvicorn app.main:app --host 0.0.0.0 --port 8005 > logs/uvicorn.log 2>&1 &

# ==========================
# 10. Start Celery Worker
# ==========================
echo "📦 Starting Celery worker..."
nohup celery -A celery_worker worker \
    --loglevel=info \
    --concurrency=1 \
    > logs/celery.log 2>&1 &

# ==========================
# 11. Start Celery Flower
# ==========================
# echo "🌸 Starting Celery Flower..."
# nohup celery -A celery_worker flower \
#     --port=5555 \
#     --url_prefix=/celery \
#     --basic_auth="${CELERY_FLOWER_USERNAME}:${CELERY_FLOWER_PASSWORD}" \
#     --concurrency=1 \
#     > logs/flower.log 2>&1 &

echo "✅ Deployment complete for $ENVIRONMENT."