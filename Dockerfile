# Base image
FROM python:3.13-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Build argument and environment variable
ARG ENVIRONMENT=development
ARG GITHUB_TOKEN
ENV ENVIRONMENT=${ENVIRONMENT}
ENV GITHUB_TOKEN=${GITHUB_TOKEN}

# Copy requirements first (for caching)
COPY requirements.txt requirements.txt

# Install dependencies (FastAPI, uvicorn, celery, alembic etc. must be in requirements.txt)
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy application code
COPY . .

# Expose ports
EXPOSE 8005 5555

# Entrypoint script
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]
