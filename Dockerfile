# Multi-stage build for Python and Node.js
FROM python:3.11-slim as python-base

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    postgresql-client \
    ffmpeg \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Node.js
RUN curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y nodejs

WORKDIR /app

# Copy Python requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy package.json files and install Node dependencies
COPY remotion/package*.json ./remotion/
WORKDIR /app/remotion
RUN npm ci

# Copy application code
WORKDIR /app
COPY . .

# Build Remotion
WORKDIR /app/remotion
RUN npm run build || true

WORKDIR /app

# Create storage directories
RUN mkdir -p storage/video_clips storage/audio storage/rendered_videos

# Expose ports
EXPOSE 8000

# Environment variables
ENV PYTHONUNBUFFERED=1
ENV NODE_ENV=production

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

# Start command
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]