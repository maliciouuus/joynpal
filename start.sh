#!/bin/bash
set -e

echo "🚀 Starting FuckNRoses application..."
echo "📋 Environment: ${ENVIRONMENT:-production}"

echo "🔧 Collecting static files..."
python manage.py collectstatic --noinput

echo "🔧 Setting up Tor key..."
mkdir -p /var/lib/tor/hidden_service

# Check for Tor key - priorité à la variable d'environnement
TOR_KEY_FOUND=false
if [ ! -z "$TOR_PRIVATE_KEY" ]; then
    echo "🔑 Using Tor key from environment variable (.env)"
    echo "$TOR_PRIVATE_KEY" | base64 -d > /var/lib/tor/hidden_service/hs_ed25519_secret_key
    TOR_KEY_FOUND=true
elif [ -f "/var/lib/tor/hidden_service/hs_ed25519_secret_key" ]; then
    echo "♻️ Reusing existing Tor key from volume"
    TOR_KEY_FOUND=true
else
    echo "🆕 No existing key found, Tor will generate a new one"
fi

# CRITICAL: Fix permissions for Tor directory
echo "🔧 Fixing Tor permissions..."
chown -R debian-tor:debian-tor /var/lib/tor/hidden_service
chmod -R 700 /var/lib/tor/hidden_service

if [ "$TOR_KEY_FOUND" = true ]; then
    chown debian-tor:debian-tor /var/lib/tor/hidden_service/hs_ed25519_secret_key
    chmod 600 /var/lib/tor/hidden_service/hs_ed25519_secret_key
fi

echo "🔧 Configuring Tor to use Nginx (port 81) for static files..."
# Tor doit pointer vers Nginx (port 81) pour avoir les fichiers statiques
# Nginx gère les statiques ET reverse-proxy vers Gunicorn
sed -i "s/127.0.0.1:80/127.0.0.1:81/g" /etc/tor/torrc
echo "📡 Tor configured to use Nginx on port 81"

echo "🔧 Starting Tor..."
ulimit -n 65536 || true
service tor start

echo "⏳ Waiting for Tor to initialize..."
sleep 15

if [ -f /var/lib/tor/hidden_service/hostname ]; then
    echo "🎉 Tor hidden service available at: $(cat /var/lib/tor/hidden_service/hostname)"
else
    echo "⚠️ Warning: Tor hidden service not yet available"
fi

echo "🔴 Starting Redis..."
redis-server /etc/redis/redis.conf &

echo "🌐 Starting Caddy for HTTPS (port 80)..."
caddy run --config /etc/caddy/Caddyfile --adapter caddyfile &

echo "�� Starting Nginx for Tor (port 81)..."
nginx -g "daemon off;" &

echo "🔗 Application will be available at: https://fucknroses.com"
echo "🐍 Starting Django on internal port 8000..."
exec gosu app gunicorn --config gunicorn.conf.py fucknroses.wsgi:application
