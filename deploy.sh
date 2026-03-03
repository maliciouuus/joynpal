#!/bin/bash

# 🚀 Script de déploiement FuckNRoses avec Caddy HTTPS automatique
# Usage: ./deploy.sh [start|stop|restart|logs|status]

set -e

# Couleurs pour les logs
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1" >&2
}

case "$1" in
    start)
        log "Démarrage des services..."
        docker-compose up -d
        log "✅ Services démarrés!"
        log "🌐 Site: https://fucknroses.com"
        ;;
    stop)
        log "Arrêt des services..."
        docker-compose down
        log "✅ Services arrêtés"
        ;;
    restart)
        log "Redémarrage des services..."
        docker-compose down
        docker-compose up -d
        log "✅ Services redémarrés"
        ;;
    logs)
        if [ -n "$2" ]; then
            docker-compose logs -f "$2"
        else
            docker-compose logs -f
        fi
        ;;
    status)
        log "Statut des services:"
        docker-compose ps
        echo ""
        log "Test de connectivité:"
        curl -I http://fucknroses.com 2>/dev/null | head -1 || echo "❌ HTTP failed"
        curl -I https://fucknroses.com 2>/dev/null | head -1 || echo "❌ HTTPS failed"
        ;;
    ssl)
        log "Vérification SSL détaillée..."
        if [ -f "./verify_ssl.sh" ]; then
            ./verify_ssl.sh
        else
            error "Script verify_ssl.sh non trouvé"
        fi
        ;;
    setup)
        log "Configuration initiale Caddy..."
        if [ -f "./setup_caddy_permissions.sh" ]; then
            ./setup_caddy_permissions.sh
        else
            error "Script setup_caddy_permissions.sh non trouvé"
        fi
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|logs [service]|status|ssl|setup}"
        echo ""
        echo "Exemples:"
        echo "  $0 start          # Démarrer tous les services"
        echo "  $0 logs caddy     # Voir les logs de Caddy"
        echo "  $0 status         # Statut des services"
        echo "  $0 ssl            # Vérification SSL détaillée"
        echo "  $0 setup          # Configuration initiale Caddy"
        exit 1
        ;;
esac 