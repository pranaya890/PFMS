FROM python:3.13-slim

# Prevent Python from writing .pyc files
ENV PYTHONDONTWRITEBYTECODE=1

# Flush Python output immediately
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN pip install uv

# Copy requirements first (better Docker caching)
COPY backend/requirements/ /tmp/requirements/

# Install dependencies if requirements exist
RUN if [ -f /tmp/requirements/base.txt ]; then \
    uv pip install --system -r /tmp/requirements/base.txt; \
    fi

# Copy project
COPY backend/ /app/

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
