import os
import multiprocessing

# Server socket
# Use environment variable or default to 0.0.0.0 for Docker
bind = os.environ.get('GUNICORN_BIND', '0.0.0.0:8000')
backlog = 2048

# Worker processes - OPTIMIZED FOR SCALE
# ✅ FIX: Use sync worker instead of gevent to fix SMTP timeout
workers = int(os.environ.get('WEB_CONCURRENCY', 4))  # Fixed to 4 workers
worker_class = "sync"  # ✅ Sync worker for proper SMTP handling
worker_tmp_dir = "/dev/shm"

# Timeout settings - INCREASED FOR SMTP EMAILS
timeout = 120  # ✅ Increased to 120s for email sending
keepalive = 10
graceful_timeout = 60  # Increased for graceful shutdown

# Restart workers
max_requests = 2000
max_requests_jitter = 200

# Preload application - DISABLED for gevent compatibility (thread-safety with DB)
preload_app = False

# Logging
loglevel = "info"
accesslog = "-"
errorlog = "-"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# Process naming
proc_name = "fucknroses_gunicorn"

# Server mechanics
daemon = False
pidfile = "/tmp/gunicorn.pid"
user = None
group = None
tmp_upload_dir = None

# SSL (if needed)
keyfile = None
certfile = None

# Enable stats
statsd_host = None

# Security
limit_request_line = 8190
limit_request_fields = 100
limit_request_field_size = 8190 