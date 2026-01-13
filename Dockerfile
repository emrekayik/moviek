# syntax=docker/dockerfile:1

ARG PYTHON_VERSION=3.10
FROM python:${PYTHON_VERSION}-slim as base

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    gcc \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy uv binary from official image
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

# Set working directory
WORKDIR /app

# Set up virtual environment
ENV VIRTUAL_ENV=/app/.venv
ENV PATH="$VIRTUAL_ENV/bin:$PATH"
ENV PYTHONUNBUFFERED=1

# Copy dependency files first for better layer caching
COPY pyproject.toml uv.lock* ./

# Install dependencies
RUN uv sync --frozen || uv sync

# Copy application source code
COPY src ./src

# Copy initialization scripts
COPY scripts ./scripts
RUN chmod +x /app/scripts/*.sh

# Create data directory
RUN mkdir -p /app/data

# Expose Streamlit port
EXPOSE 8501

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# Create entrypoint script
RUN echo '#!/bin/bash\n\
set -e\n\
echo "Checking dataset..."\n\
if [ ! -f "/app/data/ml-25m/ratings.csv" ]; then\n\
    echo "Dataset not found. Please ensure ml-25m dataset is in /app/data/"\n\
    echo "You can run: docker exec -it moviek_app bash /app/scripts/init-data.sh"\n\
fi\n\
echo "Starting Streamlit..."\n\
exec streamlit run src/app.py --server.address=0.0.0.0 --server.port=8501 --server.fileWatcherType=poll\n\
' > /app/entrypoint.sh && chmod +x /app/entrypoint.sh

# Start Streamlit application
ENTRYPOINT ["/app/entrypoint.sh"]
