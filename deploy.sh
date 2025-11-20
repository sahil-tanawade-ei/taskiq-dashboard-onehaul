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
    # Automatically export variables
    set -a
    # Strip comments (anything after #) while sourcing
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
# 3. Pip-tools install
# ==========================
if ! pip show pip-tools > /dev/null 2>&1; then
    echo "📦 Installing pip-tools..."
    pip install pip-tools
fi

# ==========================
# 4. Dependencies sync
# ==========================
echo "📦 Syncing dependencies with pip-tools..."
pip-sync requirements.txt

# ==========================
# 5. Alembic migrations
# ==========================
echo "📂 Running database migrations..."
alembic -c app/alembic/primary.ini upgrade head

# ==========================
# 6. Logs directory
# ==========================
mkdir -p logs

# ==========================
# 7. Kill old processes
# ==========================
for PORT in 8005 5555; do
    EXISTING_PID=$(lsof -ti:$PORT || true)
    if [ -n "$EXISTING_PID" ]; then
        echo "🛑 Killing existing process on port $PORT (PID: $EXISTING_PID)"
        kill -9 "$EXISTING_PID"
    fi
done

# Also kill any existing Celery worker/beat processes started previously by this script
EXISTING_CELERY_PIDS=$(pgrep -f "celery -A celery_worker" || true)
if [ -n "$EXISTING_CELERY_PIDS" ]; then
    echo "🛑 Killing existing Celery processes (PIDs: $EXISTING_CELERY_PIDS)"
    kill -9 $EXISTING_CELERY_PIDS || true
fi

# ==========================
# 8. Start FastAPI
# ==========================
echo "🚀 Starting FastAPI app..."
nohup uvicorn app.main:app --host 0.0.0.0 --port 8005 > logs/uvicorn.log 2>&1 &

# ==========================
# 9. Start Celery Worker
# ==========================
echo "📦 Starting Celery worker..."
nohup celery -A celery_worker worker \
    --loglevel=info \
    --concurrency=1 \
    > logs/celery.log 2>&1 &

# ==========================
# 10. Start Celery Beat
# ==========================
# Ensure any previous beat is stopped and then start a new beat process.
echo "⏰ Starting Celery Beat..."
# Kill specific 'celery beat' processes if present
EXISTING_BEAT_PIDS=$(pgrep -f "celery.*beat" || true)
if [ -n "$EXISTING_BEAT_PIDS" ]; then
    echo "🛑 Killing existing Celery Beat processes (PIDs: $EXISTING_BEAT_PIDS)"
    kill -9 $EXISTING_BEAT_PIDS || true
fi
nohup celery -A celery_worker beat --loglevel=info > logs/celery_beat.log 2>&1 &

# ==========================
# 11. Start Celery Flower (optional)
# ==========================
#echo "🌸 Starting Celery Flower (user: $CELERY_FLOWER_USERNAME)..."
#nohup celery -A celery_worker flower \
#    --port=5555 \
#    --url_prefix=/celery \
#    --basic_auth="${CELERY_FLOWER_USERNAME}:${CELERY_FLOWER_PASSWORD}" \
#    > logs/flower.log 2>&1 &

echo "✅ Deployment complete for $ENVIRONMENT."
