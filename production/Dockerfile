# FlowSync Customer Success FTE - Production Dockerfile
# Multi-stage build for optimized production image

FROM python:3.11-slim

# =============================================================================
# Environment Variables
# =============================================================================
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    ENVIRONMENT=production \
    LOG_LEVEL=INFO

# =============================================================================
# System Dependencies
# =============================================================================
RUN apt-get update && apt-get install -y --no-install-recommends \
    # Required for building some Python packages
    gcc \
    libpq-dev \
    # Required for health checks
    curl \
    # Clean up
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# =============================================================================
# Working Directory
# =============================================================================
WORKDIR /app

# =============================================================================
# Install Python Dependencies
# =============================================================================
# Copy requirements first for better caching
COPY production/requirements.txt /app/requirements.txt

RUN pip install --upgrade pip && \
    pip install -r /app/requirements.txt

# =============================================================================
# Copy Application Code
# =============================================================================
# Copy only production code (not tests, not development files)
COPY production/ /app/production/
COPY config.py /app/config.py
COPY context/ /app/context/

# =============================================================================
# Create Non-Root User
# =============================================================================
RUN groupadd --gid 1000 flowsync && \
    useradd --uid 1000 --gid flowsync --shell /bin/bash --create-home flowsync

# Change ownership of the app directory
RUN chown -R flowsync:flowsync /app

# Switch to non-root user
USER flowsync

# =============================================================================
# Health Check
# =============================================================================
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# =============================================================================
# Expose Port
# =============================================================================
EXPOSE 8000

# =============================================================================
# Default Command - Run FastAPI Server
# =============================================================================
CMD ["python", "-m", "uvicorn", "production.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]

# =============================================================================
# Alternative Commands (use docker-compose to override)
# =============================================================================
# Worker: python -m production.workers.message_processor
# API with reload: python -m uvicorn production.api.main:app --host 0.0.0.0 --port 8000 --reload
# Shell: /bin/bash
