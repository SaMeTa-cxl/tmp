# PCB-LLM Docker Image for Testing Environment
# Multi-stage build for optimized image size

# Stage 1: Build stage
FROM python:3.11-slim as builder

# Set working directory
WORKDIR /build

# Install system dependencies for building Python packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Stage 2: Runtime stage
FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    ANONYMIZED_TELEMETRY=False \
    CHROMA_TELEMETRY_DISABLED=True \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install runtime system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    gosu \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user for security
RUN useradd -m -u 1000 HwHiAiUser && \
    mkdir -p /app /app/storage /app/logs /app/results && \
    chown -R HwHiAiUser:HwHiAiUser /app

# Set working directory
WORKDIR /app

# Copy Python packages from builder
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY --chown=HwHiAiUser:HwHiAiUser . .

# Copy entrypoint script (as root so it can fix permissions)
COPY docker-entrypoint.sh /usr/local/bin/
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

# Copy configuration file (use example if config.yaml doesn't exist)
RUN if [ ! -f config.yaml ]; then \
        cp config.yaml.example config.yaml; \
    fi

# Create necessary directories with proper permissions
# Note: These will be overridden by mounted volumes, but entrypoint will fix permissions
RUN mkdir -p storage/chroma logs results && \
    chown -R HwHiAiUser:HwHiAiUser storage logs results

# Set entrypoint (but keep USER as root for permission fixing)
# Entrypoint will switch to  HwHiAiUser after fixing permissions
ENTRYPOINT ["docker-entrypoint.sh"]

# Expose FastAPI port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Default command: run FastAPI with uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

