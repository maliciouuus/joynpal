#!/bin/bash

# 🔧 Script de configuration des permissions Caddy
# Ce script s'assure que les répertoires Caddy ont les bonnes permissions

set -e

# Couleurs pour les logs
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

warn() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log "🔧 Configuration des permissions Caddy..."

# Créer les répertoires s'ils n'existent pas
mkdir -p ./caddy_data ./caddy_config

# Définir les permissions appropriées
# Caddy s'exécute généralement avec l'UID 1000 dans le conteneur
log "📁 Configuration des permissions pour caddy_data..."
chmod 755 ./caddy_data
chown -R 1000:1000 ./caddy_data 2>/dev/null || warn "Impossible de changer le propriétaire de caddy_data (normal si pas root)"

log "📁 Configuration des permissions pour caddy_config..."
chmod 755 ./caddy_config
chown -R 1000:1000 ./caddy_config 2>/dev/null || warn "Impossible de changer le propriétaire de caddy_config (normal si pas root)"

log "✅ Configuration des permissions terminée!"
log "📋 Répertoires créés:"
log "   - ./caddy_data (certificats Let's Encrypt)"
log "   - ./caddy_config (configuration interne Caddy)"
log ""
log "🔒 Ces répertoires garantissent la persistance des certificats SSL"
log "    même après un redémarrage ou une mise à jour du conteneur." 