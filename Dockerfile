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

# Copy dependency specification files
COPY requirements.in requirements.in
COPY requirements-dev.in requirements-dev.in

# Build argument and environment variable
ARG ENVIRONMENT=development
ENV ENVIRONMENT=${ENVIRONMENT}

# Upgrade pip and install pip-tools
RUN pip install --upgrade pip pip-tools

# Install dependencies based on environment
RUN if [ "$ENVIRONMENT" = "development" ]; then \
        pip-compile requirements-dev.in && \
        pip-sync requirements-dev.txt; \
    else \
        pip-compile requirements.in && \
        pip-sync requirements.txt; \
    fi

# Copy application code
COPY . .

# Expose ports
EXPOSE 8005 5555

# Entrypoint script
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

CMD ["/entrypoint.sh"]
