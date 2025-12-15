# ================================
# Stage 1: Build Frontend
# ================================
FROM node:18-alpine AS frontend-builder

WORKDIR /app/frontend

# Copy frontend package files
COPY frontend/package*.json ./

# Install dependencies
RUN npm ci

# Copy frontend source
COPY frontend/ ./

# Build production bundle
RUN npm run build

# ================================
# Stage 2: Backend Runtime
# ================================
FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy backend requirements and install
COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend source code
COPY backend/ ./backend/

# Copy frontend build output to static directory
# Backend expects static files at backend/static/
COPY --from=frontend-builder /app/frontend/dist ./backend/static

# Copy database file (if exists, for pre-seeded data)
COPY trading_app.db ./trading_app.db

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Default port for Railway
ENV PORT=8000

# Expose port
EXPOSE 8000

# Start the application
CMD uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT}
