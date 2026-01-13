# Stage 1: Builder
FROM python:3.13-slim as builder

WORKDIR /app

# Prevent python from writing pyc files and buffering stdout
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install build dependencies
# git: required for git+ssh dependencies in requirements.txt
# build-essential: required for compiling extensions (uvloop, etc.)
# ssh: required for git+ssh
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    git \
    ssh \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"



# Copy requirements first to leverage cache
COPY requirements.txt .

# Install dependencies
# --no-cache-dir reduces image size
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Remove pip and setuptools to save space (runtime doesn't need them)
RUN /opt/venv/bin/pip uninstall -y pip setuptools wheel

# Stage 2: Runtime
FROM python:3.13-slim

WORKDIR /app

# Prevent python from writing pyc files and buffering stdout
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Create non-root user for security
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Copy virtual environment from builder
COPY --from=builder --chown=appuser:appuser /opt/venv /opt/venv

# Set PATH to use the virtual environment
ENV PATH="/opt/venv/bin:$PATH"

# Copy application code
# .dockerignore ensures we don't copy unnecessary files
COPY --chown=appuser:appuser . .

# Copy entrypoint explicitly and make executable
COPY --chown=appuser:appuser entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Create logs directory with correct permissions
RUN mkdir -p /app/logs && chown -R appuser:appuser /app/logs


ARG ENVIRONMENT=development
ENV ENVIRONMENT=${ENVIRONMENT}

# Expose ports
EXPOSE 8005 5555

# Switch to non-root user (Commented out to ensure logging volume permissions on host are not an issue)
# USER appuser

ENTRYPOINT ["/entrypoint.sh"]
