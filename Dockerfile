# Multi-stage build for production
FROM python:3.11-slim as builder

# Install system dependencies for building
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    pkg-config \
    default-libmysqlclient-dev \
    && rm -rf /var/lib/apt/lists/*

# Create virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Production stage
FROM python:3.11-slim

# Install runtime dependencies including Tor, Caddy, Nginx, Redis
RUN apt-get update && apt-get install -y \
    gnupg \
    default-libmysqlclient-dev \
    tor \
    nginx \
    curl \
    gosu \
    && rm -rf /var/lib/apt/lists/*

# Install Caddy
RUN curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg \
    && curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | tee /etc/apt/sources.list.d/caddy-stable.list \
    && apt-get update \
    && apt-get install -y caddy

# Install Redis
RUN apt-get update && apt-get install -y redis-server \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd --create-home --shell /bin/bash app

# Create necessary directories with correct permissions
RUN mkdir -p /var/log/django /var/run/django /var/log/caddy /var/lib/caddy /var/log/nginx /var/lib/nginx /var/run/nginx /var/log/redis /var/lib/redis /var/run/redis /tmp && \
    chown -R app:app /var/log/django /var/run/django /tmp && \
    chown -R caddy:caddy /var/log/caddy /var/lib/caddy && \
    chown -R www-data:www-data /var/log/nginx /var/lib/nginx /var/run/nginx && \
    chown -R redis:redis /var/log/redis /var/lib/redis /var/run/redis && \
    chmod 755 /tmp

# Copy virtual environment from builder stage
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Set working directory
WORKDIR /app

# Copy application code
COPY . .

# Copy configuration files
COPY Caddyfile /etc/caddy/Caddyfile
COPY nginx_config/nginx.conf /etc/nginx/nginx.conf
COPY tor_config/torrc/torrc /etc/tor/torrc
COPY redis_translation.conf /etc/redis/redis.conf

# Set permissions
RUN chown -R app:app /app && \
    chmod +x start.sh

# Expose ports
EXPOSE 80 81 443

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:80/ || exit 1

# Start script
CMD ["./start.sh"]
