#!/bin/bash
set -euo pipefail

# 1. Get branch name from argument or prompt
if [ -z "${1:-}" ]; then
    read -p "Enter the git branch to deploy: " BRANCH
else
    BRANCH="$1"
fi

echo "🌀 Checking out to branch: $BRANCH"
git fetch origin
git checkout "$BRANCH"
git pull origin "$BRANCH"

# 2. Activate virtual environment
echo "🐍 Activating virtual environment..."
source venv/bin/activate

# 3. Install pip-tools if not already installed
if ! pip show pip-tools > /dev/null 2>&1; then
    echo "📦 Installing pip-tools..."
    pip install pip-tools
fi

# 4. Sync dependencies using pip-tools
echo "📦 Syncing dependencies with pip-tools..."
pip-sync requirements.txt

# 5. Run Alembic migrations
echo "📂 Running database migrations..."
alembic -c app/alembic/primary.ini upgrade head

# 6. Ensure logs directory exists
mkdir -p logs

# 7. Kill any existing process running on port 8005
EXISTING_PID=$(lsof -ti:8005 || true)
if [ -n "$EXISTING_PID" ]; then
    echo "🛑 Killing existing process on port 8005 (PID: $EXISTING_PID)"
    kill -9 "$EXISTING_PID"
fi

# 8. Start the FastAPI app with Uvicorn
echo "🚀 Starting FastAPI app..."
nohup uvicorn app.main:app --host 0.0.0.0 --port 8005 > logs/uvicorn.log 2>&1 &

# 9. (Optional) Start Celery worker
# echo "📦 Starting Celery worker..."
# nohup celery -A celery_worker worker --loglevel=info > logs/celery.log 2>&1 &

echo "✅ Deployment complete."
