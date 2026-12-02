
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_DEFAULT_TIMEOUT=120 \
    DATABASE_URL=sqlite:////app/data/app.db \
    AI_PROVIDER=auto

WORKDIR /app

# Install system dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    curl \
    ca-certificates && \
    rm -rf /var/lib/apt/lists/*

# Optional pip configuration
ARG PIP_INDEX_URL
ARG PIP_TRUSTED_HOST

RUN if [ -n "$PIP_INDEX_URL" ]; then \
        pip config set global.index-url "$PIP_INDEX_URL"; \
    fi && \
    if [ -n "$PIP_TRUSTED_HOST" ]; then \
        pip config set global.trusted-host "$PIP_TRUSTED_HOST"; \
    fi

# Copy requirements separately
COPY requirements.txt /app/requirements.txt

# Install Python dependencies directly
RUN pip install --no-cache-dir -r /app/requirements.txt

# Create application directories
RUN mkdir -p /app/data

# Copy application source
COPY app/ /app/app/
COPY tests/ /app/tests/
COPY pytest.ini /app/pytest.ini

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
