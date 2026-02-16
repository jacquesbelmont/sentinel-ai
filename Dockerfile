# =============================================================================
# SENTINEL-AI MULTI-STAGE DOCKERFILE
# =============================================================================
# Build optimized Docker images for development and production

# =============================================================================
# Stage 1: Base Python Image
# =============================================================================
FROM python:3.11-slim as base

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    POETRY_VERSION=1.7.1 \
    POETRY_HOME="/opt/poetry" \
    POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_CREATE=false

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    gcc \
    g++ \
    libpq-dev \
    libmagic1 \
    poppler-utils \
    tesseract-ocr \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN curl -sSL https://install.python-poetry.org | python3 - && \
    ln -s /opt/poetry/bin/poetry /usr/local/bin/poetry

# Set working directory
WORKDIR /app

# =============================================================================
# Stage 2: Dependencies (Cached Layer)
# =============================================================================
FROM base as dependencies

# Copy only dependency files for better layer caching
COPY pyproject.toml poetry.lock ./

# Install dependencies
RUN poetry install --no-root --only main

# =============================================================================
# Stage 3: Development Image
# =============================================================================
FROM dependencies as development

# Install dev dependencies
RUN poetry install --no-root

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p /app/data/uploads /app/data/processed /app/logs

# Expose ports
EXPOSE 8000 9090

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Default command (can be overridden in docker-compose)
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# =============================================================================
# Stage 4: Production Build
# =============================================================================
FROM dependencies as builder

# Copy application code
COPY src ./src
COPY scripts ./scripts
COPY data ./data

# Create optimized bytecode
RUN python -m compileall src/

# =============================================================================
# Stage 5: Production Image (Slim)
# =============================================================================
FROM python:3.11-slim as production

# Set environment variables for production
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    ENVIRONMENT=production

# Install only runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    libmagic1 \
    poppler-utils \
    tesseract-ocr \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd -m -u 1000 sentinel && \
    mkdir -p /app /app/data /app/logs && \
    chown -R sentinel:sentinel /app

# Set working directory
WORKDIR /app

# Copy Python dependencies from builder
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY --from=builder --chown=sentinel:sentinel /app/src ./src
COPY --from=builder --chown=sentinel:sentinel /app/scripts ./scripts
COPY --from=builder --chown=sentinel:sentinel /app/data ./data

# Switch to non-root user
USER sentinel

# Expose ports
EXPOSE 8000 9090

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Production command with Gunicorn + Uvicorn workers
CMD ["gunicorn", "src.api.main:app", \
     "--workers", "4", \
     "--worker-class", "uvicorn.workers.UvicornWorker", \
     "--bind", "0.0.0.0:8000", \
     "--access-logfile", "-", \
     "--error-logfile", "-", \
     "--log-level", "info"]

# =============================================================================
# Build Instructions:
# =============================================================================
# Development:
#   docker build --target development -t sentinel-ai:dev .
#
# Production:
#   docker build --target production -t sentinel-ai:latest .
#
# Run:
#   docker run -p 8000:8000 --env-file .env sentinel-ai:latest
# =============================================================================
