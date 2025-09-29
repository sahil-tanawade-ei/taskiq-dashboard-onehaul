# Base image
FROM python:3.13-slim

# Set workdir
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency files
COPY requirements.txt requirements.txt
COPY requirements-dev.txt requirements-dev.txt

# Install dependencies
ARG ENVIRONMENT=development
RUN pip install --upgrade pip
RUN pip install pip-tools

# Install dependencies based on environment
RUN if [ "$ENVIRONMENT" = "development" ]; then \
        pip-compile requirements-dev.in && \
        pip-sync requirements-dev.txt; \
    else \
        pip-compile requirements.in && \
        pip-sync requirements.txt; \
    fi

# Copy app code
COPY . .

# Default environment variable
ENV ENVIRONMENT=${ENVIRONMENT}

# Expose ports
EXPOSE 8005 5555

# Entrypoint script
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

CMD ["/entrypoint.sh"]
