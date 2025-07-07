#!/bin/bash
set -e

# 1. Get branch name from argument or prompt
if [ -z "$1" ]; then
    read -p "Enter the git branch to deploy: " BRANCH
else
    BRANCH="$1"
fi

echo "Checking out to branch: $BRANCH"
git fetch origin
git checkout "$BRANCH"
git pull origin "$BRANCH"

# 2. Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# 3. Install pip-tools if not present
if ! pip show pip-tools > /dev/null 2>&1; then
    echo "Installing pip-tools..."
    pip install pip-tools
fi

# 4. Sync dependencies using pip-tools
echo "Syncing dependencies with pip-tools..."
pip-sync requirements.txt

# 5. Run Alembic migrations
echo "Running database migrations..."
alembic upgrade head

# 6. Start the FastAPI app with Uvicorn (change host/port as needed)
echo "Starting FastAPI app..."
nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 > logs/uvicorn.log 2>&1 &

# 7. (Optional) Start Celery worker
# echo "Starting Celery worker..."
# nohup celery -A celery_worker worker --loglevel=info > logs/celery.log 2>&1 &

echo "Deployment complete." 